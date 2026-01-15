import aio_pika
import asyncio
import json
from db import SessionLocal
from models import Booking, BookingStatus
from dotenv import load_dotenv
import os

load_dotenv()

RABBIT_URL = os.getenv("RABBITMQ_URL")
QUEUE_CONFIRM = "booking_confirmation"


async def handle_confirmation(message: aio_pika.IncomingMessage):
    async with message.process():
        data = json.loads(message.body.decode())

        booking_id = data["booking_id"]
        status = data["status"]

        session = SessionLocal()
        booking = session.query(Booking).filter(Booking.id == booking_id).first()

        if not booking:
            session.close()
            return

        if status == "CONFIRMED":
            booking.status = BookingStatus.CONFIRMED
            booking.message = "Approved by apartment service"

        else:
            booking.status = BookingStatus.DENIED
            booking.message = data.get("reason", "Unknown error")

        session.commit()
        session.close()


async def main():
    connection = await aio_pika.connect_robust(RABBIT_URL)
    channel = await connection.channel()

    queue = await channel.declare_queue(QUEUE_CONFIRM, durable=True)

    print("Booking service listening on booking_confirmation...")
    await queue.consume(handle_confirmation)

    await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())
