import uuid

from fastapi import Request

from app.config import INSTANCE_ID
from app.crud import log_state
from app.db import SessionLocal


async def add_request_id(request: Request, call_next):
    # Prefer a gateway/client request id if supplied; otherwise generate a UUID in the API.
    request_id = (
        request.headers.get("X-Request-ID")
        or request.headers.get("Request-ID")
        or str(uuid.uuid4())
    )
    request.state.request_id = request_id

    # Health checks are intentionally excluded so they do not spam the audit tables.
    if request.url.path not in {"/", "/health"}:
        db = SessionLocal()
        try:
            log_state(
                db=db,
                request_id=request_id,
                state="RECEIVED",
                service_name=f"API-{INSTANCE_ID}",
                status="success",
                source="client",
                details=f"{request.method} {request.url.path}",
            )
        finally:
            db.close()

    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    response.headers["X-API-Instance"] = INSTANCE_ID
    return response
