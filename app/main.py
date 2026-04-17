from fastapi import FastAPI, Depends
from dotenv import load_dotenv
load_dotenv()

from app.routes import authRouter, ticketsRouter
from app.middlewares import id_injector
from app.utils import auth


app = FastAPI(title="Support Ticket Processing Platform")


app.middleware("http")(id_injector.add_request_id)

app.include_router(authRouter.router, prefix="/login", tags=["login"])

app.include_router(
   ticketsRouter.router,
   prefix="/tickets",
   dependencies=[Depends(auth.isAuthenticated)],
   tags=["tickets"]
)

@app.get("/")
def root():
   return {"message": "support Tickets API is running"}
