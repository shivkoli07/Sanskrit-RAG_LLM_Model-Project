import os
from dotenv import load_dotenv
from pymongo import AsyncMongoClient

load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI")
MONGODB_DB_NAME = os.getenv("MONGODB_DB_NAME", "granthasetu_db")

if not MONGODB_URI:
    raise RuntimeError("MONGODB_URI is missing in .env")

client = AsyncMongoClient(MONGODB_URI, serverSelectionTimeoutMS=5000)
db = client[MONGODB_DB_NAME]

# Collections
tutor_progress_col = db["tutor_progress"]