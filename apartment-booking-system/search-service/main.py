from fastapi import FastAPI, HTTPException, Query
from datetime import datetime
from models import Apartment, Booking
import asyncio
from rabbitmq import consume_apartment_events, consume_booking_events
import aio_pika
import json

app = FastAPI(title="Search Service")

# -----------------
# In-memory cache
# -----------------
apartments = {}  # id -> Apartment
bookings = []    # list of Booking objects

# -----------------
# Event handlers
# -----------------
async def handle_apartment_event(message: aio_pika.IncomingMessage):
    async with message.process():
        data = json.loads(message.body.decode())
        event_type = data.get("type")
        payload = data.get("data")

        if event_type == "apartment.added":
            apt = Apartment(
                id=payload["id"],
                name=payload["name"],
                address=payload["address"],
                noise_level=payload["noise_level"],
                floor=payload["floor"]
            )
            apartments[apt.id] = apt

        elif event_type == "apartment.removed":
            apartments.pop(payload["id"], None)

async def handle_booking_event(message: aio_pika.IncomingMessage):
    async with message.process():
        data = json.loads(message.body.decode())
        event_type = data.get("type")
        payload = data.get("data")

        if event_type == "booking.added":
            from_date = datetime.strptime(payload["from"], "%Y%m%d").date()
            to_date = datetime.strptime(payload["to"], "%Y%m%d").date()
            booking = Booking(
                id=payload["id"],
                apartment_id=payload["apartment_id"],
                from_date=from_date,
                to_date=to_date,
                status=payload.get("status", "PENDING")
            )
            bookings.append(booking)

        elif event_type == "booking.cancelled":
            bookings[:] = [b for b in bookings if b.id != payload["id"]]

# -----------------
# /search endpoint
# -----------------
@app.get("/search")
def search(from_: str = Query(...), to: str = Query(...)):
    try:
        from_date = datetime.strptime(from_, "%Y%m%d").date()
        to_date = datetime.strptime(to, "%Y%m%d").date()
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use yyyymmdd")

    available_apts = []
    for apt_id, apt in apartments.items():
        # Check bookings for this apartment
        conflict = False
        for b in bookings:
            if b.apartment_id == apt_id and b.status == "CONFIRMED":
                # overlap check
                if not (to_date < b.from_date or from_date > b.to_date):
                    conflict = True
                    break
        if not conflict:
            available_apts.append({
                "id": apt.id,
                "name": apt.name,
                "address": apt.address,
                "noise_level": apt.noise_level,
                "floor": apt.floor
            })
    return available_apts

# -----------------
# Startup tasks to run consumers
# -----------------
@app.on_event("startup")
async def startup_event():
    asyncio.create_task(consume_apartment_events(handle_apartment_event))
    asyncio.create_task(consume_booking_events(handle_booking_event))
