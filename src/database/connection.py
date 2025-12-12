import psycopg2
from psycopg2 import pool
from typing import List
from ..config.settings import settings

class DatabaseManager:
    def __init__(self):
        self.pool = psycopg2.pool.ThreadedConnectionPool(
            1, 10,
            settings.DATABASE_URL
        )
    
    def get_connection(self):
        return self.pool.getconn()
    
    def return_connection(self, conn):
        self.pool.putconn(conn)
    
    def vector_to_literal(self, vec: List[float]) -> str:
        return "[" + ",".join(map(str, vec)) + "]"

db_manager = DatabaseManager()