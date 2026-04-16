import json
import pika

RABBITMQ_HOST = "rabbitmq"
QUEUE_NAME = "support_tickets"


def publish_ticket(ticket_id: int, request_id: int):
    connection = pika.BlockingConnection(pika.ConnectionParameters(host=RABBITMQ_HOST))
    channel = connection.channel()

    channel.queue_declare(queue=QUEUE_NAME, durable=True)

    message = json.dumps({"ticket_id": ticket_id, "request_id":request_id})

    channel.basic_publish(
        exchange="",
        routing_key=QUEUE_NAME,
        body=message,
        properties=pika.BasicProperties(delivery_mode=2),
    )

    connection.close()
