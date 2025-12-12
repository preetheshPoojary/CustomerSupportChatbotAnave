from typing import List, Dict
from ..embeddings.embedding_service import embedding_service
from ..database.operations import retrieve_documents
from ..config.settings import settings

class DocumentRetriever:
    def __init__(self):
        self.embedding_service = embedding_service
    
    def retrieve_top_k(self, query: str, top_k: int = None) -> List[Dict]:
        if top_k is None:
            top_k = settings.TOP_K
        
        query_vector = self.embedding_service.embed_query(query)
        return retrieve_documents(query_vector, top_k)

retriever = DocumentRetriever()