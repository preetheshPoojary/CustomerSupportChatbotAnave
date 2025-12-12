from langchain_ollama import OllamaEmbeddings
from langchain_groq import ChatGroq
from ..config.settings import settings

class EmbeddingService:
    def __init__(self):
        self.embedding_model = OllamaEmbeddings(model=settings.EMBEDDING_MODEL)
        self.llm = ChatGroq(
            api_key=settings.GROQ_API_KEY,
            model=settings.LLM_MODEL,
            temperature=0.1
        )
    
    def embed_query(self, text: str):
        return self.embedding_model.embed_query(text)
    
    def get_llm(self):
        return self.llm

embedding_service = EmbeddingService()