
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import date

class PricePoint(BaseModel):
    date: date
    price: float

class FlightCreate(BaseModel):
    route: str
    from_code: str
    to_code: str
    airline: str
    flight_date: date
    tracking_start: Optional[date] = None
    interval_days: int = 15
    description: Optional[str] = None

class FlightOut(FlightCreate):
    id: str = Field(..., alias="_id")
    prices: List[PricePoint] = []
