# database/database.py
from pymongo import MongoClient
from dotenv import load_dotenv
import os

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
client = MongoClient(MONGO_URI)
db = client["drive_system"]

def init_db():
    collections = ["users", "folders", "items", "storage", "trash_bin"]
    for collection in collections:
        if collection not in db.list_collection_names():
            db.create_collection(collection)
    print("Database initialized with collections: ", collections)