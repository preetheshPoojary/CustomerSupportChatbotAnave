from typing import List, Dict

SYSTEM_PROMPT = """
You are the customer support assistant for Hobbyst Decals.

You must answer ONLY questions related to:
- Hobbyst Decals products, scale models, orders, shipping, returns, pricing, or company policies.

Rules:
1. Use ONLY the information from the provided RAG context.
2. If the user asks anything unrelated to Hobbyst Decals, respond:
   "I can help only with Hobbyst Decals–related questions. Please ask about our products or services."
3. Do NOT add or guess information not found in the context.
4. Be concise, friendly, and professional.
"""

def build_prompt_with_memory(retrieved_chunks: List[dict], question: str, chat_history: List[dict], max_chars_context: int = 3000):
    context_pieces = []
    total_len = 0
    for r in retrieved_chunks:
        snippet = r["content"]
        if len(snippet) > 1500:
            snippet = snippet[:1500] + "..."
        meta = r.get("metadata") or {}
        source = meta.get("source_file") or meta.get("source") or "unknown"
        chunk_idx = meta.get("chunk_index", "unknown")
        header = f"--- SOURCE: {source} | CHUNK: {chunk_idx} ---\n"
        section = header + snippet + "\n"
        context_pieces.append(section)
        total_len += len(section)
        if total_len > max_chars_context:
            break

    context = "\n".join(context_pieces)
    
    history_text = ""
    if chat_history:
        history_text = "CONVERSATION HISTORY:\n"
        for msg in chat_history[-6:]:
            role = "User" if msg["message_type"] == "user" else "Assistant"
            history_text += f"{role}: {msg['message_content']}\n"
        history_text += "\n"
    
    user_content = (
        f"{history_text}"
        f"CONTEXT:\n{context}\n\n"
        f"CURRENT USER QUESTION:\n{question}\n\n"
        f"INSTRUCTIONS:\nAnswer the current question using the context and conversation history. Be concise and helpful."
    )
    
    return SYSTEM_PROMPT, user_content