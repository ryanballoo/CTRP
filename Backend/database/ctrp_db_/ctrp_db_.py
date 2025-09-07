# this file creates and verifies the CTRP MongoDB database

from pymongo import MongoClient
from dotenv import load_dotenv
import os

load_dotenv()

# Connect to MongoDB Atlas or local MongoDB
client = MongoClient(os.getenv("MONGO_URI"))
db_name = os.getenv("MONGO_DB_NAME", "ctrp_db")

# Create or connect to the database
db = client[db_name]

# Optional: Check or create essential collections
required_collections = [
    "users", "simulations", "simulation_assignments",
    "user_responses", "responses", "progress",
    "activity_logs", "risk_scores", "content_library"
]

for name in required_collections:
    if name not in db.list_collection_names():
        db.create_collection(name)
        print(f"Created collection: {name}")
    else:
        print(f"Collection already exists: {name}")

print(f"\nMongoDB Database '{db_name}' is ready.")

