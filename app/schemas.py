from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


class TicketCreate(BaseModel):
    requester_name: str
    requester_email: EmailStr
    title: str
    description: str
    category: Optional[str] = None


class TicketResponse(BaseModel):
    id: int
    request_id: str
    requester_name: str
    requester_email: EmailStr
    title: str
    description: str
    category: Optional[str] = None
    priority: Optional[str] = None
    assigned_team: Optional[str] = None
    status: str
    error_message: Optional[str] = None

    class Config:
        from_attributes = True


class TicketAcceptedResponse(TicketResponse):
    api_instance: str
    message: str = "Ticket accepted and queued"


class AuditLogResponse(BaseModel):
    id: int
    timestamp: datetime
    service_name: str
    request_id: str
    action: str
    status: str
    source: str
    payload: Optional[str] = None

    class Config:
        from_attributes = True


class RequestStateResponse(BaseModel):
    id: int
    timestamp: datetime
    request_id: str
    state: str
    service_name: str
    status: str
    source: str
    details: Optional[str] = None

    class Config:
        from_attributes = True
