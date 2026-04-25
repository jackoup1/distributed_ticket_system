import json
import time

import pika
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.config import (
    DATABASE_URL,
    RABBITMQ_HOST,
    RABBITMQ_PASSWORD,
    RABBITMQ_QUEUE,
    RABBITMQ_USER,
)
from app.crud import log_state
from app.models import Ticket
from app.service_identity import verify_signature

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def process_ticket_logic(ticket: Ticket):
    # Simulate work. A title containing this phrase intentionally triggers FAILED.
    time.sleep(2)
    if "simulate failure" in ticket.title.lower():
        raise RuntimeError("Simulated worker failure for demonstration")


def _fail_and_ack(ch, method, db, request_id: str, ticket_id: int | None, details: str):
    if ticket_id is not None:
        ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
        if ticket:
            ticket.status = "failed"
            ticket.error_message = details
            db.commit()

    log_state(
        db=db,
        request_id=request_id,
        state="FAILED",
        service_name="WORKER",
        status="failure",
        source="service:worker",
        details=details,
    )
    ch.basic_ack(delivery_tag=method.delivery_tag)


def callback(ch, method, properties, body):
    db = SessionLocal()
    request_id = "UNKNOWN_ID"
    ticket_id = None

    try:
        data = json.loads(body.decode("utf-8"))
        ticket_id = data.get("ticket_id")
        request_id = data.get("request_id", "UNKNOWN_ID")
        source_service = data.get("source_service", "UNKNOWN_SERVICE")
        signature = data.get("signature", "")

        if not isinstance(ticket_id, int):
            _fail_and_ack(ch, method, db, request_id, None, "Invalid message: ticket_id missing")
            return

        if not verify_signature(request_id, ticket_id, source_service, signature):
            _fail_and_ack(
                ch,
                method,
                db,
                request_id,
                ticket_id,
                f"Invalid service identity from {source_service}",
            )
            return

        log_state(
            db=db,
            request_id=request_id,
            state="CONSUMED",
            service_name="WORKER",
            status="success",
            source=source_service,
            details=f"Ticket {ticket_id} consumed from RabbitMQ",
        )

        ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
        if not ticket:
            _fail_and_ack(ch, method, db, request_id, ticket_id, f"Ticket {ticket_id} not found")
            return

        ticket.status = "processing"
        ticket.error_message = None
        db.commit()

        process_ticket_logic(ticket)

        ticket.status = "completed"
        ticket.error_message = None
        db.commit()

        log_state(
            db=db,
            request_id=request_id,
            state="PROCESSED",
            service_name="WORKER",
            status="success",
            source="service:worker",
            details=f"Ticket {ticket_id} processed successfully",
        )
        ch.basic_ack(delivery_tag=method.delivery_tag)

    except Exception as exc:
        _fail_and_ack(ch, method, db, request_id, ticket_id, str(exc))
    finally:
        db.close()


def connect_rabbitmq_with_retry():
    credentials = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASSWORD)
    while True:
        try:
            print("Trying to connect to RabbitMQ...", flush=True)
            connection = pika.BlockingConnection(
                pika.ConnectionParameters(
                    host=RABBITMQ_HOST,
                    credentials=credentials,
                    heartbeat=600,
                    blocked_connection_timeout=300,
                )
            )
            print("Connected to RabbitMQ successfully.", flush=True)
            return connection
        except pika.exceptions.AMQPConnectionError:
            print("RabbitMQ not ready yet. Retrying in 5 seconds...", flush=True)
            time.sleep(5)


def main():
    connection = connect_rabbitmq_with_retry()
    channel = connection.channel()
    channel.queue_declare(queue=RABBITMQ_QUEUE, durable=True)
    channel.basic_qos(prefetch_count=1)
    channel.basic_consume(queue=RABBITMQ_QUEUE, on_message_callback=callback)
    print("Worker is waiting for messages...", flush=True)
    channel.start_consuming()


if __name__ == "__main__":
    main()
