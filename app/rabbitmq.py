import json
import time

import pika

from app.config import RABBITMQ_HOST, RABBITMQ_PASSWORD, RABBITMQ_QUEUE, RABBITMQ_USER
from app.service_identity import build_signature


def _connection(max_retries: int = 10, retry_delay: int = 3):
    credentials = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASSWORD)
    params = pika.ConnectionParameters(
        host=RABBITMQ_HOST,
        credentials=credentials,
        heartbeat=600,
        blocked_connection_timeout=300,
    )

    last_error = None
    for _ in range(max_retries):
        try:
            return pika.BlockingConnection(params)
        except pika.exceptions.AMQPConnectionError as exc:
            last_error = exc
            time.sleep(retry_delay)
    raise RuntimeError(f"Could not connect to RabbitMQ: {last_error}")


def publish_ticket(ticket_id: int, request_id: str, source_service: str):
    connection = _connection()
    channel = connection.channel()
    channel.queue_declare(queue=RABBITMQ_QUEUE, durable=True)

    message = {
        "ticket_id": ticket_id,
        "request_id": request_id,
        "source_service": source_service,
        "signature": build_signature(request_id, ticket_id, source_service),
    }

    channel.basic_publish(
        exchange="",
        routing_key=RABBITMQ_QUEUE,
        body=json.dumps(message).encode("utf-8"),
        properties=pika.BasicProperties(
            delivery_mode=2,
            content_type="application/json",
        ),
    )
    connection.close()
