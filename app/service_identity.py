import hashlib
import hmac

from app.config import SERVICE_SHARED_SECRET


def build_signature(request_id: str, ticket_id: int, source_service: str) -> str:
    message = f"{request_id}:{ticket_id}:{source_service}".encode("utf-8")
    return hmac.new(
        SERVICE_SHARED_SECRET.encode("utf-8"),
        message,
        hashlib.sha256,
    ).hexdigest()


def verify_signature(request_id: str, ticket_id: int, source_service: str, signature: str) -> bool:
    expected = build_signature(request_id, ticket_id, source_service)
    return hmac.compare_digest(expected, signature)
