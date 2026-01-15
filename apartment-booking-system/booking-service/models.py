from sqlalchemy import Column, Integer, String, Date, Enum
import enum
from db import Base

class BookingStatus(str, enum.Enum):
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    DENIED = "DENIED"

class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    apartment_id = Column(String(100), index=True)
    user_name = Column(String(255))
    from_date = Column(Date)
    to_date = Column(Date)
    status = Column(Enum(BookingStatus), default=BookingStatus.PENDING)
    message = Column(String(500), default="")
