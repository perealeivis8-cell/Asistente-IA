from pydantic import BaseModel
from typing import Optional


class ChatRequest(BaseModel):
    name: Optional[str] = None
    message: str 
    session_id: str
    
    

class ChatResponse(BaseModel):
    reply: str