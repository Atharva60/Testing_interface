import os

from dotenv import load_dotenv
from pymongo import ASCENDING, MongoClient


load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI")
if not MONGODB_URI:
    raise RuntimeError("MONGODB_URI is required")

client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=5000)
database = client[os.getenv("DATABASE_NAME", "testing_environment")]


def create_table(table_name):
    """Create a MongoDB collection if it does not already exist."""
    if table_name not in database.list_collection_names():
        database.create_collection(table_name)
    return database[table_name]


def insert_row(table_name, row):
    """Insert one dictionary into a collection."""
    return create_table(table_name).insert_one(row).inserted_id


def delete_row(table_name, query):
    """Delete the first document matching a query."""
    return create_table(table_name).delete_one(query).deleted_count


def list_tables():
    """Return all collection names in the testing database."""
    return sorted(database.list_collection_names())


def get_rows(table_name):
    """Return all documents in a collection."""
    return list(create_table(table_name).find())


def close_database():
    client.close()
