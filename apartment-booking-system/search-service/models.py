from datetime import date

class Apartment:
    def __init__(self, id: str, name: str, address: str, noise_level: int, floor: int):
        self.id = id
        self.name = name
        self.address = address
        self.noise_level = noise_level
        self.floor = floor

class Booking:
    def __init__(self, id: int, apartment_id: str, from_date: date, to_date: date, status: str):
        self.id = id
        self.apartment_id = apartment_id
        self.from_date = from_date
        self.to_date = to_date
        self.status = status
