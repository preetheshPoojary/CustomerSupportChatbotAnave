import json
import psycopg2.extras
from typing import List, Dict, Optional
from ..database.connection import db_manager

class ChatMemory:
    @staticmethod
    def save_message(user_id: str, session_id: str, message_type: str, content: str, metadata: dict = None):
        conn = db_manager.get_connection()
        try:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO chat_history (user_id, session_id, message_type, message_content, metadata)
                VALUES (%s, %s, %s, %s, %s)
            """, (user_id, session_id, message_type, content, json.dumps(metadata) if metadata else None))
            conn.commit()
            cur.close()
        finally:
            db_manager.return_connection(conn)
    
    @staticmethod
    def get_chat_history(user_id: str, session_id: str, limit: int = 10) -> List[Dict]:
        conn = db_manager.get_connection()
        try:
            cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cur.execute("""
                SELECT message_type, message_content, timestamp
                FROM chat_history 
                WHERE user_id = %s AND session_id = %s
                ORDER BY timestamp DESC
                LIMIT %s
            """, (user_id, session_id, limit))
            rows = cur.fetchall()
            cur.close()
            return list(reversed(rows))
        finally:
            db_manager.return_connection(conn)

chat_memory = ChatMemory()