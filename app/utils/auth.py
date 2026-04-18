from fastapi import Request,  HTTPException, Depends, Header
from sqlalchemy.orm import Session
import os
from jose import jwt
from app.crud import log_event
from app.db import get_db



def isAuthenticated(request: Request, authorization: str = Header(None), db: Session = Depends(get_db)):

   if not authorization or not authorization.startswith("Bearer"):
      raise HTTPException(status_code=401,detail="Unauthorized missing token")
   

   try:
      token = authorization.split(" ")[1]
      payload = jwt.decode(token, os.getenv("SECRET_KEY"), algorithms=[os.getenv("HASHING_ALGORITHM")])

      request.state.user = payload

      #LOG : AUTHENTICATED
      log_event(db,request.state.request_id,"API", "AUTHENTICATED","SUCCESS",payload=f"User: {payload.get('name')}")

      return payload
   
   except:
      log_event(db,request.state.request_id,"API", "AUTHENTICATED","FALIURE",payload=f'INVALID TOKEN')
      raise HTTPException(status_code=401, detail="Unauthorized Invalid token")