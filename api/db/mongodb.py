# api/db/mongodb.py
import motor.motor_asyncio
import os

MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
client = motor.motor_asyncio.AsyncIOMotorClient(MONGO_URL)
db = client["studio_ai"]

# Collections
songs_collection     = db["songs"]
jobs_collection      = db["jobs"]
users_collection     = db["users"]
uploads_collection   = db["uploads"]
