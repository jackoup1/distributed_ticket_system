from fastapi import Depends, Header, HTTPException, Request
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from app.config import HASHING_ALGORITHM, SECRET_KEY
from app.crud import log_state
from app.db import get_db


def isAuthenticated(
    request: Request,
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
):
    request_id = getattr(request.state, "request_id", "UNKNOWN_ID")

    if not authorization or not authorization.startswith("Bearer "):
        log_state(
            db=db,
            request_id=request_id,
            state="FAILED",
            service_name="API-AUTH",
            status="failure",
            source="client",
            details="Missing Bearer token",
        )
        raise HTTPException(status_code=401, detail="Unauthorized: missing Bearer token")

    token = authorization.split(" ", 1)[1].strip()
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[HASHING_ALGORITHM])
        request.state.user = payload
        log_state(
            db=db,
            request_id=request_id,
            state="AUTHENTICATED",
            service_name="API-AUTH",
            status="success",
            source="client",
            details=f"User: {payload.get('name') or payload.get('sub')}",
        )
        return payload
    except JWTError as exc:
        log_state(
            db=db,
            request_id=request_id,
            state="FAILED",
            service_name="API-AUTH",
            status="failure",
            source="client",
            details=f"Invalid token: {exc}",
        )
        raise HTTPException(status_code=401, detail="Unauthorized: invalid token")
