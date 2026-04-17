from fastapi import APIRouter,HTTPException,Request , Depends
from sqlalchemy.orm import Session

from app.schemas import TicketCreate, TicketResponse
from app.crud import create_ticket, get_tickets, get_ticket
from app.rabbitmq import publish_ticket
from app.db import get_db
from app.crud import log_event

router = APIRouter()



@router.post("/", response_model=TicketResponse)
def submit_ticket(ticket: TicketCreate,request:Request, db: Session = Depends(get_db)):

    request_id = request.state.request_id

    db_ticket = create_ticket(db, ticket)

    try:
        publish_ticket(db_ticket.id, request_id)
        #LOG : QUEUED
        log_event(db,request_id,"API","TICKET_QUEUED","SUCCESS",payload=f"Ticket ID: {db_ticket.id}")

    except Exception as e:
        #LOG : FALIURE
        log_event(db, request_id, "API", "TICEKT_QUEUED", "FAILURE", payload=str(e))
        raise HTTPException(
            status_code=500, detail=f"Ticket saved but queue publish failed: {str(e)}"
        )

    return db_ticket


@router.get("/", response_model=list[TicketResponse])
def list_tickets(db: Session = Depends(get_db)):

    return get_tickets(db)


@router.get("/{ticket_id}", response_model=TicketResponse)
def read_ticket(ticket_id: int, db: Session = Depends(get_db)):
    ticket = get_ticket(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket
