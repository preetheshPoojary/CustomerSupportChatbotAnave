from pydantic import BaseModel
from typing import Optional
from ..config.settings import settings

class AskRequest(BaseModel):
    question: str
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    top_k: int = settings.TOP_K