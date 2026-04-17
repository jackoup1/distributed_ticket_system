from sqlalchemy.orm import Session
from app.models import Ticket
from app.schemas import TicketCreate
from app.models import AuditLog


def assign_priority(category: str | None) -> str:
    if category == "technical":
        return "high"
    if category == "billing":
        return "medium"
    if category == "account":
        return "high"
    return "low"


def assign_team(category: str | None) -> str:
    if category == "technical":
        return "Technical Support"
    if category == "billing":
        return "Billing Team"
    if category == "account":
        return "Account Access Team"
    return "General Support"


def create_ticket(db: Session, ticket: TicketCreate) -> Ticket:
    db_ticket = Ticket(
        requester_name=ticket.requester_name,
        requester_email=ticket.requester_email,
        title=ticket.title,
        description=ticket.description,
        category=ticket.category,
        priority=assign_priority(ticket.category),
        assigned_team=assign_team(ticket.category),
        status="queued",
    )
    db.add(db_ticket)
    db.commit()
    db.refresh(db_ticket)
    return db_ticket


def get_ticket(db: Session, ticket_id: int):
    return db.query(Ticket).filter(Ticket.id == ticket_id).first()


def get_tickets(db: Session):
    return db.query(Ticket).order_by(Ticket.id.asc()).all()


def update_ticket_status(
    db: Session, ticket_id: int, status: str, error_message: str | None = None
):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if ticket:
        ticket.status = status
        ticket.error_message = error_message
        db.commit()
        db.refresh(ticket)
    return ticket


def log_event(db: Session, request_id: str, service: str, action: str, status: str, payload: str = None):
    new_log = AuditLog(
        request_id=request_id,
        service=service,
        action=action,
        status=status,
        payload=payload
    )
    db.add(new_log)
    db.commit()
    db.refresh(new_log)
    return new_log