from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from jose import jwt
from app.crud import log_event
from app.db import get_db
import os

router =APIRouter()


@router.get("/{name}")
def login(request:Request, name: str = "unknown", db:Session =Depends(get_db)):

   expiration = datetime.utcnow() + timedelta(hours=1)
   payload = {
      "name":name,
      "exp":expiration
   }
   token = jwt.encode(payload, os.getenv("SECRET_KEY"),algorithm=os.getenv("HASHING_ALGORITHM"))
   #LOG
   log_event(db,request.state.request_id,"API","LOGIN","SUCESS")
   return {"access_toekn":token}