from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from db import Base, engine, SessionLocal
from models import Booking, BookingStatus
from schemas import BookingResponse
from rabbitmq import send_booking_request
from datetime import datetime
import asyncio

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Booking Service")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ----------------------
# Helper: parse yyyymmdd
# ----------------------
def parse_yyyymmdd(date_str: str):
    try:
        return datetime.strptime(date_str, "%Y%m%d").date()
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid date format: {date_str}. Use yyyymmdd")


# ----------------------
# /add?apartment=...&from_=yyyymmdd&to=yyyymmdd&who=...
# ----------------------
@app.get("/add", response_model=BookingResponse)
async def add_booking(apartment: str, from_: str, to: str, who: str, db: Session = Depends(get_db)):
    try:
        from_date = parse_yyyymmdd(from_)
        to_date = parse_yyyymmdd(to)

        booking = Booking(
            apartment_id=apartment,
            user_name=who,
            from_date=from_date,
            to_date=to_date,
            status=BookingStatus.PENDING
        )
        db.add(booking)
        db.commit()
        db.refresh(booking)

        # Send async message to RabbitMQ
        asyncio.create_task(send_booking_request({
            "action": "add",
            "booking_id": booking.id,
            "apartment_id": apartment,
            "from": from_,
            "to": to
        }))

        return booking
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ----------------------
# /cancel?id=...
# ----------------------
@app.get("/cancel")
async def cancel_booking(id: int, db: Session = Depends(get_db)):
    booking = db.query(Booking).filter(Booking.id == id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    db.delete(booking)
    db.commit()
    return {"status": "cancelled", "id": id}


# ----------------------
# /change?id=...&from_=yyyymmdd&to=yyyymmdd
# ----------------------
@app.get("/change", response_model=BookingResponse)
async def change_booking(id: int, from_: str, to: str, db: Session = Depends(get_db)):
    booking = db.query(Booking).filter(Booking.id == id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    new_from = parse_yyyymmdd(from_)
    new_to = parse_yyyymmdd(to)

    booking.from_date = new_from
    booking.to_date = new_to
    booking.status = BookingStatus.PENDING

    db.commit()
    db.refresh(booking)

    asyncio.create_task(send_booking_request({
        "action": "change",
        "booking_id": id,
        "apartment_id": booking.apartment_id,
        "from": from_,
        "to": to
    }))

    return booking


# ----------------------
# /list
# ----------------------
@app.get("/list", response_model=list[BookingResponse])
async def list_bookings(db: Session = Depends(get_db)):
    bookings = db.query(Booking).all()
    return bookings
