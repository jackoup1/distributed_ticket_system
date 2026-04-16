from fastapi import Request
import uuid


async def add_request_id(request: Request, call_next):

   # Check if header exists (from Nginx), otherwise generate new one
   request_id = request.headers.get("Request-ID", str(uuid.uuid4()))

   # Attach to request state so endpoints can access it  
   request.state.request_id = request_id

   response = await call_next(request)
   
   response.headers["Request-ID"] = request_id
   return response