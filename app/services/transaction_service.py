from datetime import date, datetime, time, timedelta

from bson import ObjectId
from bson.errors import InvalidId
from pymongo.errors import PyMongoError

from app.database.connection import transactions_collection
from app.utils.exceptions import (
    DatabaseOperationError,
    TransactionNotFoundError,
)
from app.utils.logging_config import logger


def _to_mongo_datetime(value: date) -> datetime:
    if isinstance(value, datetime):
        return value
    return datetime.combine(value, time.min)


def serialize_transaction(transaction: dict) -> dict:
    """Convert a MongoDB document into API-friendly data."""
    if not transaction:
        return transaction

    serialized = dict(transaction)
    if "_id" in serialized:
        serialized["id"] = str(serialized.pop("_id"))
    transaction_date = serialized.get("transaction_date")
    if isinstance(transaction_date, datetime):
        serialized["transaction_date"] = transaction_date.date().isoformat()
    elif isinstance(transaction_date, date):
        serialized["transaction_date"] = transaction_date.isoformat()
    return serialized


def create_transaction(data: dict) -> dict:
    """Create a new income or expense transaction."""
    try:
        document = dict(data)
        if isinstance(document.get("transaction_date"), date):
            document["transaction_date"] = _to_mongo_datetime(
                document["transaction_date"]
            )
        result = transactions_collection.insert_one(document)
        transaction = transactions_collection.find_one({"_id": result.inserted_id})
        logger.info("Transaction created: %s", result.inserted_id)
        return serialize_transaction(transaction)
    except PyMongoError as error:
        logger.exception("Failed to create transaction")
        raise DatabaseOperationError("Failed to create transaction") from error


def get_all_transactions(
    category: str | None = None,
    transaction_type: str | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
) -> list[dict]:
    """Retrieve transactions, optionally filtered."""
    query = {}
    if category:
        query["category"] = category
    if transaction_type:
        query["transaction_type"] = transaction_type
    if start_date or end_date:
        date_query = {}
        if start_date:
            date_query["$gte"] = _to_mongo_datetime(start_date)
        if end_date:
            date_query["$lt"] = _to_mongo_datetime(end_date + timedelta(days=1))
        query["transaction_date"] = date_query

    try:
        transactions = list(transactions_collection.find(query))
        return [serialize_transaction(transaction) for transaction in transactions]
    except PyMongoError as error:
        logger.exception("Failed to retrieve transactions")
        raise DatabaseOperationError("Failed to retrieve transactions") from error


def get_transaction_by_id(transaction_id: str) -> dict:
    """Retrieve one transaction by ID."""
    try:
        object_id = ObjectId(transaction_id)
    except (InvalidId, TypeError) as error:
        raise TransactionNotFoundError("Transaction not found") from error

    try:
        transaction = transactions_collection.find_one({"_id": object_id})
    except PyMongoError as error:
        logger.exception("Failed to retrieve transaction")
        raise DatabaseOperationError("Failed to retrieve transaction") from error

    if not transaction:
        raise TransactionNotFoundError("Transaction not found")
    return serialize_transaction(transaction)


def update_transaction(transaction_id: str, data: dict) -> dict:
    """Update one transaction."""
    try:
        object_id = ObjectId(transaction_id)
    except (InvalidId, TypeError) as error:
        raise TransactionNotFoundError("Transaction not found") from error

    try:
        update_data = dict(data)
        transaction_date = update_data.get("transaction_date")
        if isinstance(transaction_date, date):
            update_data["transaction_date"] = _to_mongo_datetime(transaction_date)
        result = transactions_collection.update_one(
            {"_id": object_id},
            {"$set": update_data},
        )
        if result.matched_count == 0:
            raise TransactionNotFoundError("Transaction not found")
        transaction = transactions_collection.find_one({"_id": object_id})
        logger.info("Transaction updated: %s", transaction_id)
        return serialize_transaction(transaction)
    except PyMongoError as error:
        logger.exception("Failed to update transaction")
        raise DatabaseOperationError("Failed to update transaction") from error


def delete_transaction(transaction_id: str) -> bool:
    """Delete one transaction."""
    try:
        object_id = ObjectId(transaction_id)
    except (InvalidId, TypeError) as error:
        raise TransactionNotFoundError("Transaction not found") from error

    try:
        result = transactions_collection.delete_one({"_id": object_id})
        if result.deleted_count == 0:
            raise TransactionNotFoundError("Transaction not found")
        logger.info("Transaction deleted: %s", transaction_id)
        return True
    except PyMongoError as error:
        logger.exception("Failed to delete transaction")
        raise DatabaseOperationError("Failed to delete transaction") from error
