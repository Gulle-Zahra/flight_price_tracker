
from fastapi import APIRouter, HTTPException
from .db import flights_col
from .models import FlightCreate
from bson import ObjectId
from datetime import datetime, date, timedelta
from .searcher import searcher
import asyncio

router = APIRouter()

@router.post("/seed")
async def seed_route():
   
    from . import seed
    await seed.seed_once()
    await searcher.rebuild()
    return {"status": "seeded"}

@router.post("/flights")
async def create_flight(f: FlightCreate):
    doc = f.dict()
   
    if not doc.get("tracking_start"):
        flight_date = doc["flight_date"]
        doc["tracking_start"] = (flight_date - timedelta(days=180)).isoformat()
    
    doc["prices"] = []
    res = await flights_col.insert_one(doc)
    await searcher.rebuild()
    return {"id": str(res.inserted_id)}

@router.get("/flights/{flight_id}")
async def get_flight(flight_id: str):
    doc = await flights_col.find_one({"_id": ObjectId(flight_id)})
    if not doc:
        raise HTTPException(status_code=404, detail="Not found")
    doc["_id"] = str(doc["_id"])
    return doc


@router.get("/flights")
async def list_flights(limit: int = 50):
   
    out = []
    cursor = flights_col.find({}).sort("flight_date", 1).limit(limit)
    async for d in cursor:
        d["_id"] = str(d["_id"])
        out.append({
            "id": d["_id"],
            "route": d["route"],
            "airline": d["airline"],
            "flight_date": d["flight_date"],
            "prices": d.get("prices", []),
            "interval_days": d.get("interval_days", 15)
        })
    return {"count": len(out), "flights": out}


@router.get("/track/series")
async def get_series(route: str):
   
    cursor = flights_col.find({"route": route})
    out = []
    async for d in cursor:
        out.append({
            "id": str(d["_id"]),
            "route": d["route"],
            "airline": d["airline"],
            "flight_date": d["flight_date"],
            "prices": d.get("prices", [])
        })
    if not out:
        raise HTTPException(status_code=404, detail="No flights found for this route")
    return {"route": route, "flights": out}


@router.get("/search")
async def search(q: str, top_k: int = 10, alpha: float = 0.7):
   
    res = searcher.search(q, top_k=top_k, alpha=alpha)
    return {"query": q, "alpha": alpha, "results": res}


@router.post("/auto-track")
async def auto_track(route: str, airline: str, flight_date: str, interval_days: int = 15):
    
    from datetime import datetime, timedelta
    import random

    flight_dt = datetime.fromisoformat(flight_date).date()
    tracking_start = flight_dt - timedelta(days=180)

   
    base_price = random.uniform(300, 700)
    prices = []
    current_date = tracking_start

    while current_date <= flight_dt:
        volatility = 1 + (1 / max(1, (flight_dt - current_date).days / 30))
        price = max(100, round(base_price + random.uniform(-20, 25) * volatility, 2))
        prices.append({
            "date": current_date.isoformat(),
            "price": price
        })
        current_date += timedelta(days=interval_days)

    
    doc = {
        "route": route,
        "airline": airline,
        "flight_date": flight_dt.isoformat(),
        "tracking_start": tracking_start.isoformat(),
        "interval_days": interval_days,
        "prices": prices,
        "auto_generated": True
    }
    res = await flights_col.insert_one(doc)
    await searcher.rebuild()

    return {
        "id": str(res.inserted_id),
        "route": route,
        "airline": airline,
        "flight_date": flight_dt.isoformat(),
        "interval_days": interval_days,
        "prices": prices
    }
