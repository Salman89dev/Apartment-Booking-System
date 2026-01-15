from sqlalchemy import Column, String, Integer
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class Apartment(Base):
    __tablename__ = "apartments"

    id = Column(String(100), primary_key=True)
    name = Column(String(200))
    address = Column(String(200))
    noise_level = Column(Integer)
    floor = Column(Integer)
