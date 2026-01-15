from pydantic import BaseModel
from datetime import date
from enum import Enum

class BookingStatus(str, Enum):
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    DENIED = "DENIED"

class BookingBase(BaseModel):
    apartment_id: str
    user_name: str
    from_date: date
    to_date: date

class BookingCreate(BookingBase):
    pass

class BookingResponse(BookingBase):
    id: int
    status: BookingStatus
    message: str

    model_config = {"from_attributes": True}

class ApartmentBase(BaseModel):
    id: str
    name: str
    address: str
    noise_level: int
    floor: int

class ApartmentResponse(ApartmentBase):
    pass
