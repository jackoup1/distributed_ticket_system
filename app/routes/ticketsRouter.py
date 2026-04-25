from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy.orm import Session

from app.config import INSTANCE_ID
from app.crud import (
    create_ticket,
    get_audit_logs,
    get_request_states,
    get_ticket,
    get_tickets,
    log_state,
)
from app.db import get_db
from app.rabbitmq import publish_ticket
from app.schemas import (
    AuditLogResponse,
    RequestStateResponse,
    TicketAcceptedResponse,
    TicketCreate,
    TicketResponse,
)

router = APIRouter()


def _accepted_response(db_ticket) -> TicketAcceptedResponse:
    return TicketAcceptedResponse(
        id=db_ticket.id,
        request_id=db_ticket.request_id,
        requester_name=db_ticket.requester_name,
        requester_email=db_ticket.requester_email,
        title=db_ticket.title,
        description=db_ticket.description,
        category=db_ticket.category,
        priority=db_ticket.priority,
        assigned_team=db_ticket.assigned_team,
        status=db_ticket.status,
        error_message=db_ticket.error_message,
        api_instance=INSTANCE_ID,
    )


@router.post("/", response_model=TicketAcceptedResponse)
def submit_ticket(
    ticket: TicketCreate,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
):
    request_id = request.state.request_id
    response.headers["X-API-Instance"] = INSTANCE_ID
    response.headers["X-Request-ID"] = request_id

    db_ticket = create_ticket(db, ticket, request_id=request_id)

    try:
        publish_ticket(db_ticket.id, request_id, source_service=f"API-{INSTANCE_ID}")
        log_state(
            db=db,
            request_id=request_id,
            state="QUEUED",
            service_name=f"API-{INSTANCE_ID}",
            status="success",
            source="service:api",
            details=f"Ticket {db_ticket.id} was published to RabbitMQ",
        )
    except Exception as exc:
        log_state(
            db=db,
            request_id=request_id,
            state="FAILED",
            service_name=f"API-{INSTANCE_ID}",
            status="failure",
            source="service:api",
            details=f"Ticket saved but queue publish failed: {exc}",
        )
        db_ticket.status = "failed"
        db_ticket.error_message = str(exc)
        db.commit()
        raise HTTPException(
            status_code=500,
            detail=f"Ticket saved but queue publish failed: {exc}",
        )

    return _accepted_response(db_ticket)


@router.get("/", response_model=list[TicketResponse])
def list_tickets(db: Session = Depends(get_db)):
    return get_tickets(db)


@router.get("/{ticket_id}", response_model=TicketResponse)
def read_ticket(ticket_id: int, db: Session = Depends(get_db)):
    ticket = get_ticket(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket


@router.get("/observability/audit-logs", response_model=list[AuditLogResponse])
def audit_logs(limit: int = 100, db: Session = Depends(get_db)):
    return get_audit_logs(db, limit=limit)


@router.get("/observability/states", response_model=list[RequestStateResponse])
def request_states(
    request_id: str | None = None,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    return get_request_states(db, request_id=request_id, limit=limit)
