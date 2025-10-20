
from motor.motor_asyncio import AsyncIOMotorClient
import os

MONGO_URI = os.environ.get("MONGO_URI", "mongodb://mongo:27017")
DB_NAME = os.environ.get("DB_NAME", "flight_tracker")

client = AsyncIOMotorClient(MONGO_URI)
db = client[DB_NAME]
flights_col = db["flights"]
