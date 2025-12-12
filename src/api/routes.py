import uuid
from fastapi import FastAPI
from .models import AskRequest
from ..rag.graph import rag_graph
from ..memory.chat_memory import chat_memory

app = FastAPI(title="RAG Service with Memory")

@app.get("/")
def root():
    return {"message": "RAG Service with Memory is running", "endpoints": ["/ask", "/history"]}

@app.post("/ask")
def ask(req: AskRequest):
    user_id = req.user_id or str(uuid.uuid4())
    session_id = req.session_id or str(uuid.uuid4())
    
    initial_state = {
        "user_id": user_id,
        "session_id": session_id,
        "question": req.question,
        "top_k": req.top_k,
        "chat_history": [],
        "retrieved_docs": [],
        "system_content": "",
        "user_content": "",
        "answer": "",
        "sources": []
    }
    
    try:
        result = rag_graph.invoke(initial_state)
        
        return {
            "answer": result["answer"],
            "sources": result["sources"],
            "retrieved": result["retrieved_docs"],
            "user_id": user_id,
            "session_id": session_id
        }
    except Exception as e:
        return {
            "answer": "I'm experiencing technical difficulties. Please try again.",
            "sources": [],
            "retrieved": [],
            "user_id": user_id,
            "session_id": session_id,
            "error": str(e)
        }

@app.get("/history/{user_id}/{session_id}")
def get_history(user_id: str, session_id: str, limit: int = 20):
    try:
        history = chat_memory.get_chat_history(user_id, session_id, limit)
        return {"history": history}
    except Exception as e:
        return {"error": f"Failed to retrieve chat history: {str(e)}", "history": []}