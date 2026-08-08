import os
import logging

from dotenv import load_dotenv
from pymongo import MongoClient

from logging_util import configure_logging


load_dotenv()
configure_logging()
logger = logging.getLogger("database")

MONGODB_URI = os.getenv("MONGODB_URI")
if not MONGODB_URI:
    raise RuntimeError("MONGODB_URI is required")

client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=5000)
database_name = os.getenv("DATABASE_NAME", "testing_environment")
database = client[database_name]
logger.info({"event": "database_client_created", "database": database_name})


def create_table(table_name):
    """Create a MongoDB collection if it does not already exist."""
    if table_name not in database.list_collection_names():
        logger.info({"event": "table_creation_started", "table": table_name})
        database.create_collection(table_name)
        logger.info({"event": "table_creation_completed", "table": table_name})
    else:
        logger.info({"event": "table_found", "table": table_name})
    return database[table_name]


def insert_row(table_name, row):
    """Insert one dictionary into a collection."""
    logger.info({"event": "row_insert_started", "table": table_name})
    row_id = create_table(table_name).insert_one(row).inserted_id
    logger.info({"event": "row_insert_completed", "table": table_name, "row_id": str(row_id)})
    return row_id


def delete_row(table_name, query):
    """Delete the first document matching a query."""
    logger.info({"event": "row_delete_started", "table": table_name})
    deleted_count = create_table(table_name).delete_one(query).deleted_count
    logger.info({"event": "row_delete_completed", "table": table_name, "deleted_count": deleted_count})
    return deleted_count


def list_tables():
    """Return all collection names in the testing database."""
    tables = sorted(database.list_collection_names())
    logger.info({"event": "tables_listed", "table_count": len(tables)})
    return tables


def get_rows(table_name):
    """Return all documents in a collection."""
    rows = list(create_table(table_name).find())
    logger.info({"event": "rows_loaded", "table": table_name, "row_count": len(rows)})
    return rows


def close_database():
    logger.info({"event": "database_client_closing", "database": database_name})
    client.close()
