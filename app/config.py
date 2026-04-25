import os
from dotenv import load_dotenv

load_dotenv()


def env(name: str, default: str | None = None) -> str:
    value = os.getenv(name, default)
    if value is None:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


SECRET_KEY = env("SECRET_KEY", "change-this-demo-secret")
HASHING_ALGORITHM = env("HASHING_ALGORITHM", "HS256")
SERVICE_SHARED_SECRET = env("SERVICE_SHARED_SECRET", "change-this-service-secret")

POSTGRES_USER = env("POSTGRES_USER", "postgres")
POSTGRES_PASSWORD = env("POSTGRES_PASSWORD", "postgres")
POSTGRES_DB = env("POSTGRES_DB", "support_system")
POSTGRES_HOST = env("POSTGRES_HOST", "postgres")
POSTGRES_PORT = env("POSTGRES_PORT", "5432")
DATABASE_URL = env(
    "DATABASE_URL",
    f"postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}",
)

RABBITMQ_HOST = env("RABBITMQ_HOST", "rabbitmq")
RABBITMQ_USER = env("RABBITMQ_USER", "guest")
RABBITMQ_PASSWORD = env("RABBITMQ_PASSWORD", "guest")
RABBITMQ_QUEUE = env("RABBITMQ_QUEUE", "support_tickets")

INSTANCE_ID = env("INSTANCE_ID", "unknown")
