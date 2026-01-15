import aio_pika
import asyncio
import json
import os
from dotenv import load_dotenv

load_dotenv()
RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost/")

async def publish_event(event_type, data):
    try:
        connection = await aio_pika.connect_robust(RABBITMQ_URL)
        async with connection:
            channel = await connection.channel()
            queue = await channel.declare_queue("apartment-events", durable=True)
            message = {
                "type": event_type,
                "data": data
            }
            await channel.default_exchange.publish(
                aio_pika.Message(body=json.dumps(message).encode()),
                routing_key="apartment-events"
            )
    except Exception as e:
        print(f"RabbitMQ error: {e}")
