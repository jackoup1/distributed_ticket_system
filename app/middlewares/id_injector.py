from fastapi import Request
from app.db import SessionLocal
from app.crud import log_event
import uuid


async def add_request_id(request: Request, call_next):

   # Check if header exists (from Nginx), otherwise generate new one
   request_id = request.headers.get("Request-ID", str(uuid.uuid4()))

   # Attach to request state so endpoints can access it  
   request.state.request_id = request_id
   
   # LOG: RECEIVED
   db = SessionLocal()
   log_event(db, request_id, "API", "REQUEST_RECEIVED", "SUCCESS")
   db.close()

   response = await call_next(request)
   
   response.headers["Request-ID"] = request_id
   return response