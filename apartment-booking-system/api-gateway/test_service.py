import os
import pika
import json
from dotenv import load_dotenv

load_dotenv()

url = os.getenv("RABBITMQ_URL")
params = pika.URLParameters(url)
connection = pika.BlockingConnection(params)
channel = connection.channel()

channel.queue_declare(queue='booking_queue', durable=True)

# Example booking
booking = {
    "id": 1,
    "name": "Salman",
    "email": "salman@example.com",
    "phone": "+15551234567",
    "date": "2026-01-15",
    "time": "10:00 AM",
    "service": "Appartment 1"
}

channel.basic_publish(
    exchange='',
    routing_key='booking_queue',
    body=json.dumps(booking),
    properties=pika.BasicProperties(delivery_mode=2)  # persistent
)

print("Booking published!")
connection.close()