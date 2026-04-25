from sqlalchemy.orm import Session

from app.models import AuditLog, RequestState, Ticket
from app.schemas import TicketCreate

REQUIRED_STATES = {"RECEIVED", "AUTHENTICATED", "QUEUED", "CONSUMED", "PROCESSED", "FAILED"}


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


def create_ticket(db: Session, ticket: TicketCreate, request_id: str) -> Ticket:
    db_ticket = Ticket(
        request_id=request_id,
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


def get_audit_logs(db: Session, limit: int = 100):
    return db.query(AuditLog).order_by(AuditLog.id.desc()).limit(limit).all()


def get_request_states(db: Session, request_id: str | None = None, limit: int = 100):
    query = db.query(RequestState).order_by(RequestState.id.asc())
    if request_id:
        query = query.filter(RequestState.request_id == request_id)
    return query.limit(limit).all()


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


def log_event(
    db: Session,
    request_id: str,
    service_name: str,
    action: str,
    status: str,
    source: str,
    payload: str | None = None,
):
    log = AuditLog(
        request_id=request_id,
        service_name=service_name,
        action=action,
        status=status,
        source=source,
        payload=payload,
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return log


def log_state(
    db: Session,
    request_id: str,
    state: str,
    service_name: str,
    status: str,
    source: str,
    details: str | None = None,
):
    if state not in REQUIRED_STATES:
        raise ValueError(f"Invalid request state: {state}")

    row = RequestState(
        request_id=request_id,
        state=state,
        service_name=service_name,
        status=status,
        source=source,
        details=details,
    )
    db.add(row)
    db.commit()
    db.refresh(row)

    # Every state transition is also an audit log entry.
    log_event(
        db=db,
        request_id=request_id,
        service_name=service_name,
        action=state,
        status=status,
        source=source,
        payload=details,
    )
    return row
