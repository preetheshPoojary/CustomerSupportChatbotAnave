import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    DATABASE_URL = os.getenv("DATABASE_URL")
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "tazarov/all-minilm-l6-v2-f32")
    LLM_MODEL = os.getenv("LLM_MODEL", "llama-3.1-8b-instant")
    TOP_K = int(os.getenv("TOP_K", "4"))
    
    @classmethod
    def validate(cls):
        if not cls.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY not set in .env")
        if not cls.DATABASE_URL:
            raise ValueError("DATABASE_URL not set in .env")

settings = Settings()