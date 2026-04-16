from fastapi import Request, Header, HTTPException
import os
from jose import jwt



def isAuthenticated(request: Request, authorization: str = Header(None)):

   if not authorization or not authorization.startswith("Bearer"):
      raise HTTPException(status_code=401,detail="Unauthorized missing token")
   

   try:
      token = authorization.split(" ")[1]
      payload = jwt.decode(token, os.getenv("SECRET_KEY"), algorithms=[os.getenv("HASHING_ALGORITHM")])

      request.state.user = payload
      print("mabrook")
      return payload
   
   except:
      raise HTTPException(status_code=401, detail="Unauthorized Invalid token")