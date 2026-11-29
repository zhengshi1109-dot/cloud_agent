from pydantic import BaseModel
from datetime import datetime

class SessionOut(BaseModel):
    id: str
    title: str
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True

class MessageOut(BaseModel):
    id: str
    session_id: str
    role: str
    content: str
    log: str
    created_at: datetime

    class Config:
        orm_mode = True
