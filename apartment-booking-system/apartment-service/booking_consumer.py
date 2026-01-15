import aio_pika
import asyncio
import json
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Apartment
from dotenv import load_dotenv
import os
import datetime

load_dotenv()

# Apartment DB
DB_HOST = os.getenv("DB_HOST")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME")

DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

# Rabbit
RABBITMQ_URL = os.getenv("RABBITMQ_URL")

QUEUE_REQUEST = "booking_request"
QUEUE_CONFIRM = "booking_confirmation"


async def send_confirmation(result: dict):
    connection = await aio_pika.connect_robust(RABBITMQ_URL)
    channel = await connection.channel()

    await channel.default_exchange.publish(
        aio_pika.Message(body=json.dumps(result).encode()),
        routing_key=QUEUE_CONFIRM
    )
    await connection.close()


async def process_message(message: aio_pika.IncomingMessage):
    async with message.process():
        payload = json.loads(message.body.decode())
        session = SessionLocal()

        action = payload["action"]
        booking_id = payload["booking_id"]
        apartment_id = payload["apartment_id"]
        from_date = datetime.datetime.strptime(payload["from"], "%Y%m%d").date()
        to_date = datetime.datetime.strptime(payload["to"], "%Y%m%d").date()

        # Check apartment exists
        apt = session.query(Apartment).filter_by(id=apartment_id).first()
        if not apt:
            await send_confirmation({
                "booking_id": booking_id,
                "status": "DENIED",
                "reason": "Apartment does not exist"
            })
            session.close()
            return

        # (IMPORTANT)
        # Booking availability check is done inside Booking service DB.
        # Apartment service does NOT check time collisions.
        # The assignment says apartment service checks availability,
        # but it has no booking DB, so it can only confirm existence.

        await send_confirmation({
            "booking_id": booking_id,
            "status": "CONFIRMED"
        })

        session.close()


async def main():
    connection = await aio_pika.connect_robust(RABBITMQ_URL)
    channel = await connection.channel()

    queue = await channel.declare_queue(QUEUE_REQUEST, durable=True)

    print("Apartment service listening for booking_request messages...")
    await queue.consume(process_message)

    await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())
