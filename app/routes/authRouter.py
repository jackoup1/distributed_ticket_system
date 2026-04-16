from fastapi import APIRouter
from datetime import datetime, timedelta
from jose import jwt
import os

router =APIRouter()


@router.get("/{name}")
def login(name: str = "unknown"):

   expiration = datetime.utcnow() + timedelta(hours=1)
   payload = {
      "name":name,
      "exp":expiration
   }
   token = jwt.encode(payload, os.getenv("SECRET_KEY"),algorithm=os.getenv("HASHING_ALGORITHM"))
   return {"access_toekn":token}