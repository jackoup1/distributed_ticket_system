from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Request
from jose import jwt
from sqlalchemy.orm import Session

from app.config import HASHING_ALGORITHM, SECRET_KEY
from app.crud import log_event
from app.db import get_db

router = APIRouter()


@router.get("/{name}")
def login(request: Request, name: str = "unknown", db: Session = Depends(get_db)):
    expiration = datetime.now(timezone.utc) + timedelta(hours=1)
    payload = {
        "name": name,
        "sub": name,
        "exp": expiration,
    }
    token = jwt.encode(payload, SECRET_KEY, algorithm=HASHING_ALGORITHM)

    log_event(
        db=db,
        request_id=request.state.request_id,
        service_name="API-AUTH",
        action="LOGIN_TOKEN_ISSUED",
        status="success",
        source="client",
        payload=f"User: {name}",
    )
    return {"access_token": token, "token_type": "bearer"}
