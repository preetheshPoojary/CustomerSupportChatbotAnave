import psycopg2.extras
from typing import List, Dict
from .connection import db_manager

def retrieve_documents(query_vector: List[float], top_k: int) -> List[Dict]:
    vec_literal = db_manager.vector_to_literal(query_vector)
    
    sql = """
    SELECT id, content, metadata,
           (1 - (embedding <=> %s)) as similarity,
           embedding <=> %s as distance
    FROM documents
    ORDER BY embedding <=> %s
    LIMIT %s;
    """
    
    conn = db_manager.get_connection()
    try:
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute(sql, (vec_literal, vec_literal, vec_literal, top_k))
        rows = cur.fetchall()
        cur.close()
        
        return [{
            "id": r["id"],
            "content": r["content"],
            "metadata": r["metadata"],
            "similarity": float(r["similarity"]) if r["similarity"] else None,
            "distance": float(r["distance"]) if r["distance"] else None
        } for r in rows]
    finally:
        db_manager.return_connection(conn)