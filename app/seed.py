
import asyncio
from datetime import date, timedelta, datetime
import random
from .db import flights_col
from bson import ObjectId

SAMPLE = [
    ("LHE","BKK","AirPak","2026-01-15"),
    ("LHE","JED","ArabAir","2026-03-10"),
    ("SIN","BKK","Tiger","2025-12-01"),
    ("DXB","LHR","Emir","2026-06-20"),
    ("LHE","DXB","FlyPK","2026-02-05"),
    ("KHI","JED","PakistanAir","2026-04-18"),
    ("LHE","KUL","AirAsia","2026-05-30"),
    ("ISB","BOM","Indigo","2025-11-25"),
    ("DEL","SIN","SpiceJet","2026-07-14"),
    ("KHI","DXB","Emir","2026-08-09"),
]

def generate_timeseries(flight_date_str, interval_days=15, months_before=6):
    flight_date = datetime.fromisoformat(flight_date_str).date()
    start = flight_date - timedelta(days=months_before*30)
  
    dates = []
    d = start
    while d <= flight_date:
        dates.append(d)
        d = d + timedelta(days=interval_days)
  
    price = random.uniform(300, 900)
    pts = []
    for dt in dates:
       
        days_to_flight = (flight_date - dt).days
        volatility = 1 + (1 / max(1, days_to_flight/30))
        price_change = random.uniform(-10, 15) * volatility
        price = max(50, round(price + price_change, 2))
        pts.append({"date": dt.isoformat(), "price": price})
    return pts

async def seed_once():
    await flights_col.delete_many({})
    docs = []
    for a,b,airline,flight_date in SAMPLE:
        doc = {
            "route": f"{a}→{b}",
            "from": a,
            "to": b,
            "airline": airline,
            "flight_date": flight_date,
            "tracking_start": (datetime.fromisoformat(flight_date).date() - timedelta(days=180)).isoformat(),
            "interval_days": 15,
            "description": f"Flight {a}-{b} operated by {airline} in economy class.",
            "prices": generate_timeseries(flight_date, interval_days=15)
        }
        docs.append(doc)
    await flights_col.insert_many(docs)
    print("Seeded", len(docs), "documents.")

if __name__ == "__main__":
    asyncio.run(seed_once())
