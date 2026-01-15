from fastapi import FastAPI
from db import SessionLocal, engine
from models import Base, Apartment
from uuid import uuid4
import asyncio
from rabbitmq import publish_event

Base.metadata.create_all(bind=engine)

app = FastAPI()


@app.get("/apartment/add")
async def add_apartment(name: str, address: str, noiselevel: int, floor: int):
    session = SessionLocal()
    try:
        apartment = Apartment(
            id=str(uuid4()),
            name=name,
            address=address,
            noise_level=noiselevel,
            floor=floor
        )
        session.add(apartment)
        session.commit()

        asyncio.create_task(
            publish_event("apartment.added", {
                "id": apartment.id,
                "name": apartment.name,
                "address": apartment.address,
                "noise_level": apartment.noise_level,
                "floor": apartment.floor
            })
        )

        return {"status": "Apartment added", "id": apartment.id}
    finally:
        session.close()


@app.get("/apartment/remove")
async def remove_apartment(id: str):
    session = SessionLocal()
    try:
        apt = session.query(Apartment).filter_by(id=id).first()
        if not apt:
            return {"error": "Not found"}

        session.delete(apt)
        session.commit()

        asyncio.create_task(
            publish_event("apartment.removed", {"id": id})
        )

        return {"status": "Apartment removed"}
    finally:
        session.close()


@app.get("/apartment/list")
async def list_apartments():
    session = SessionLocal()
    try:
        apartments = session.query(Apartment).all()
        return [
            {
                "id": apt.id,
                "name": apt.name,
                "address": apt.address,
                "noise_level": apt.noise_level,
                "floor": apt.floor
            }
            for apt in apartments
        ]
    finally:
        session.close()
