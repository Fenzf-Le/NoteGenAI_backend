from pymongo.mongo_client import MongoClient
from pymongo.server_api import ServerApi
from dotenv import load_dotenv
import os

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
client = MongoClient(MONGO_URI, server_api=ServerApi('1'))

try:
    client.admin.command('ping')
    print("Pinged your deployment. You successfully connected to MongoDB!")
except Exception as e:
    print(e)

db = client["drive_system"]

def init_db():
    collections = ["users", "folders", "items", "storage", "trash_bin", "momo_payment", "payments"]
    for collection in collections:
        if collection not in db.list_collection_names():
            db.create_collection(collection)
    print("Database initialized with collections: ", collections)