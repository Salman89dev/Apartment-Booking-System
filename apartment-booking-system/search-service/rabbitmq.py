import aio_pika
import asyncio
import json
import os
from dotenv import load_dotenv

load_dotenv()
RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost/")
APARTMENT_QUEUE = "apartment-events"
BOOKING_QUEUE = "booking-events"

async def consume_apartment_events(callback):
    connection = await aio_pika.connect_robust(RABBITMQ_URL)
    async with connection:
        channel = await connection.channel()
        queue = await channel.declare_queue(APARTMENT_QUEUE, durable=True)
        await queue.consume(callback)
        await asyncio.Future()  # run forever

async def consume_booking_events(callback):
    connection = await aio_pika.connect_robust(RABBITMQ_URL)
    async with connection:
        channel = await connection.channel()
        queue = await channel.declare_queue(BOOKING_QUEUE, durable=True)
        await queue.consume(callback)
        await asyncio.Future()  # run forever
