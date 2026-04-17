import json
import time
import pika
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.crud import log_event

from app.models import Ticket

DATABASE_URL = "postgresql://postgres:postgres@postgres:5432/support_system"
RABBITMQ_HOST = "rabbitmq"
QUEUE_NAME = "support_tickets"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def process_ticket_logic(ticket: Ticket):
    time.sleep(5)

    if "simulate failure" in ticket.title.lower():
        raise Exception("Simulated worker failure for demonstration")


def callback(ch, method, properties, body):
    data = json.loads(body)
    ticket_id = data["ticket_id"]
    
    #Extract the UUID passed from the API
    request_id = data.get("request_id", "UNKNOWN_ID")

    db = SessionLocal()
    try:
        # Track that the message was picked up from RabbitMQ
        log_event(db, request_id, "WORKER", "TICKET_CONSUMED", "SUCCESS", payload=f"Ticket {ticket_id}")

        ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
        if not ticket:
            print(f"Ticket {ticket_id} not found", flush=True)
            ch.basic_ack(delivery_tag=method.delivery_tag)
            return

        ticket.status = "processing"
        ticket.error_message = None
        db.commit()
        print(f"Ticket {ticket_id} set to processing", flush=True)
        log_event(db,request_id, "WORKER", "TICKET_PROCESSING", "SUCCESS", payload=f"ticket: {ticket_id}")

        process_ticket_logic(ticket)

        ticket.status = "completed"
        db.commit()
        print(f"Ticket {ticket_id} completed", flush=True)
        #LOG
        log_event(db,request_id,"WORKER","TICKET_PROCESSED","SUCCESS",payload=f"ticket: {ticket_id}")

        ch.basic_ack(delivery_tag=method.delivery_tag)

    except Exception as e:
        ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
        if ticket:
            ticket.status = "failed"
            ticket.error_message = str(e)
            db.commit()
            print(f"Ticket {ticket_id} failed: {str(e)}", flush=True)
            log_event(db,request_id,"WORKER","TICKET_PROCESSED","FALIURE",payload=str(e))

        ch.basic_ack(delivery_tag=method.delivery_tag)

    finally:
        db.close()


def connect_rabbitmq_with_retry():
    while True:
        try:
            print("Trying to connect to RabbitMQ...", flush=True)
            connection = pika.BlockingConnection(
                pika.ConnectionParameters(
                    host=RABBITMQ_HOST, heartbeat=600, blocked_connection_timeout=300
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

    channel.queue_declare(queue=QUEUE_NAME, durable=True)
    channel.basic_qos(prefetch_count=1)
    channel.basic_consume(queue=QUEUE_NAME, on_message_callback=callback)

    print("Worker is waiting for messages...", flush=True)
    channel.start_consuming()


if __name__ == "__main__":
    main()
