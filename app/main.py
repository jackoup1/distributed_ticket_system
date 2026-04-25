from fastapi import Depends, FastAPI, Response

from app.config import INSTANCE_ID
from app.db import Base, engine
from app.middlewares import id_injector
from app.routes import authRouter, ticketsRouter
from app.schemas import TicketAcceptedResponse
from app.utils import auth

app = FastAPI(title="Secure Distributed Ticket Processing System")

app.middleware("http")(id_injector.add_request_id)


@app.on_event("startup")
def startup():
    # init.sql creates the schema on a fresh DB. This is a safety net for local runs.
    Base.metadata.create_all(bind=engine)


app.include_router(authRouter.router, prefix="/login", tags=["login"])
app.include_router(
    ticketsRouter.router,
    prefix="/tickets",
    dependencies=[Depends(auth.isAuthenticated)],
    tags=["tickets"],
)

# Assignment-friendly endpoint name. It points to the same processing flow as POST /tickets/.
app.add_api_route(
    "/task",
    ticketsRouter.submit_ticket,
    methods=["POST"],
    response_model=TicketAcceptedResponse,
    dependencies=[Depends(auth.isAuthenticated)],
    tags=["task"],
)


@app.get("/")
def root(response: Response):
    response.headers["X-API-Instance"] = INSTANCE_ID
    return {
        "message": "Secure distributed ticket system is running",
        "instance": INSTANCE_ID,
    }


@app.get("/health")
def health(response: Response):
    response.headers["X-API-Instance"] = INSTANCE_ID
    return {"status": "ok", "instance": INSTANCE_ID}
