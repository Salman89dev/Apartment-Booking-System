from pydantic import BaseModel
from datetime import date
from models import BookingStatus

class BookingCreate(BaseModel):
    apartment_id: str
    user_name: str
    from_date: date
    to_date: date

class BookingResponse(BaseModel):
    id: int
    apartment_id: str
    user_name: str
    from_date: date
    to_date: date
    status: BookingStatus
    message: str

    model_config = {"from_attributes": True}
