from pymongo import MongoClient
from pymongo.errors import PyMongoError

from app.config import DATABASE_NAME, MONGO_URI
from app.utils.logging_config import logger

client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
database = client[DATABASE_NAME]
transactions_collection = database["transactions"]


def check_database_connection() -> bool:
    """Check whether MongoDB is available."""
    try:
        client.admin.command("ping")
        logger.info("MongoDB connected successfully")
        return True
    except PyMongoError:
        logger.exception("MongoDB connection failed")
        return False
