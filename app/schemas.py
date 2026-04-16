from pydantic import BaseModel, EmailStr
from typing import Optional


class TicketCreate(BaseModel):
    requester_name: str
    requester_email: EmailStr
    title: str
    description: str
    category: Optional[str] = None


class TicketResponse(BaseModel):
    id: int
    requester_name: str
    requester_email: EmailStr
    title: str
    description: str
    category: Optional[str] = None
    priority: Optional[str] = None
    assigned_team: Optional[str] = None
    status: str
    error_message: Optional[str] = None

# SQLAlchemy object -> API response 
# Pydantic model -> API response
    class Config:
        from_attributes = True
