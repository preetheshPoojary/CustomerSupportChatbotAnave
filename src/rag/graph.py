from typing_extensions import TypedDict
from typing import List, Dict
from langgraph.graph import StateGraph, END
from langchain_core.messages import SystemMessage, HumanMessage

from .retriever import retriever
from .prompts import build_prompt_with_memory
from ..memory.chat_memory import chat_memory
from ..embeddings.embedding_service import embedding_service

class RAGState(TypedDict):
    user_id: str
    session_id: str
    question: str
    top_k: int
    chat_history: List[dict]
    retrieved_docs: List[dict]
    system_content: str
    user_content: str
    answer: str
    sources: List[dict]

def memory_node(state: RAGState) -> RAGState:
    history = chat_memory.get_chat_history(state["user_id"], state["session_id"])
    state["chat_history"] = history
    return state

def should_retrieve(state: RAGState) -> str:
    simple_queries = ["hi", "hello", "hey", "thanks", "thank you", "bye", "goodbye"]
    question_lower = state["question"].lower().strip()
    return "simple_response" if question_lower in simple_queries else "retrieve"

def simple_response_node(state: RAGState) -> RAGState:
    responses = {
        "hi": "Hello! I'm here to help with questions about Hobbyst Decals. What can I assist you with?",
        "hello": "Hi there! How can I help you with Hobbyst Decals today?",
        "hey": "Hey! What can I help you with regarding Hobbyst Decals?",
        "thanks": "You're welcome! Is there anything else I can help you with?",
        "thank you": "You're very welcome! Feel free to ask if you have more questions.",
        "bye": "Goodbye! Feel free to return if you have more questions about Hobbyst Decals.",
        "goodbye": "Goodbye! Have a great day!"
    }
    
    question_lower = state["question"].lower().strip()
    state["answer"] = responses.get(question_lower, "How can I help you with Hobbyst Decals today?")
    state["sources"] = []
    state["retrieved_docs"] = []
    
    try:
        chat_memory.save_message(state["user_id"], state["session_id"], "user", state["question"])
        chat_memory.save_message(state["user_id"], state["session_id"], "assistant", state["answer"])
    except Exception:
        pass
    
    return state

def retrieve_node(state: RAGState) -> RAGState:
    retrieved = retriever.retrieve_top_k(state["question"], state["top_k"])
    state["retrieved_docs"] = retrieved
    return state

def prompt_node(state: RAGState) -> RAGState:
    system_content, user_content = build_prompt_with_memory(
        state["retrieved_docs"], 
        state["question"], 
        state["chat_history"]
    )
    state["system_content"] = system_content
    state["user_content"] = user_content
    return state

def generate_node(state: RAGState) -> RAGState:
    messages = [
        SystemMessage(content=state["system_content"]),
        HumanMessage(content=state["user_content"])
    ]
    
    try:
        llm = embedding_service.get_llm()
        response = llm.invoke(messages)
        state["answer"] = response.content
        
        sources = []
        for r in state["retrieved_docs"]:
            meta = r.get("metadata") or {}
            source = meta.get("source_file") or meta.get("source") or "unknown"
            chunk_index = meta.get("chunk_index", None)
            sources.append({
                "id": r["id"], 
                "source": source, 
                "chunk_index": chunk_index, 
                "similarity": r.get("similarity")
            })
        state["sources"] = sources
        
        try:
            chat_memory.save_message(state["user_id"], state["session_id"], "user", state["question"])
            chat_memory.save_message(state["user_id"], state["session_id"], "assistant", state["answer"])
        except Exception:
            pass
        
    except Exception:
        state["answer"] = "I'm experiencing technical difficulties. Please try again in a moment."
        state["sources"] = []
    
    return state

def create_rag_graph():
    workflow = StateGraph(RAGState)
    workflow.add_node("memory", memory_node)
    workflow.add_node("simple_response", simple_response_node)
    workflow.add_node("retrieve", retrieve_node)
    workflow.add_node("prompt", prompt_node)
    workflow.add_node("generate", generate_node)

    workflow.set_entry_point("memory")
    workflow.add_conditional_edges(
        "memory",
        should_retrieve,
        {
            "simple_response": "simple_response",
            "retrieve": "retrieve"
        }
    )
    workflow.add_edge("simple_response", END)
    workflow.add_edge("retrieve", "prompt")
    workflow.add_edge("prompt", "generate")
    workflow.add_edge("generate", END)

    return workflow.compile()

rag_graph = create_rag_graph()