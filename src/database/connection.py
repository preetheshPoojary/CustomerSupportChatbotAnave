import psycopg2
from psycopg2 import pool, OperationalError
from typing import List
from ..config.settings import settings

class DatabaseManager:
    def __init__(self):
        self.pool = psycopg2.pool.ThreadedConnectionPool(
            minconn=1,
            maxconn=10,
            dsn=settings.DATABASE_URL,
            keepalives=1,
            keepalives_idle=30,
            keepalives_interval=10,
            keepalives_count=5
        )
    
    def get_connection(self):
        conn = self.pool.getconn()
        try:
            # Test if connection is alive
            conn.isolation_level
        except (OperationalError, psycopg2.InterfaceError):
            # Connection is dead, close and get new one
            self.pool.putconn(conn, close=True)
            conn = self.pool.getconn()
        return conn
    
    def return_connection(self, conn):
        self.pool.putconn(conn)
    
    def vector_to_literal(self, vec: List[float]) -> str:
        return "[" + ",".join(map(str, vec)) + "]"

db_manager = DatabaseManager()
