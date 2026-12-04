from fastapi import APIRouter, HTTPException
from pymongo.errors import PyMongoError

from app.database.connection import transactions_collection
from app.utils.logging_config import logger

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get("/summary")
def get_summary():
    try:
        pipeline = [
            {
                "$group": {
                    "_id": "$transaction_type",
                    "total": {"$sum": "$amount_paise"},
                }
            }
        ]
        results = list(transactions_collection.aggregate(pipeline))
        summary = {
            "total_income_paise": 0,
            "total_expenses_paise": 0,
        }
        for result in results:
            if result["_id"] == "income":
                summary["total_income_paise"] = result["total"]
            elif result["_id"] == "expense":
                summary["total_expenses_paise"] = result["total"]
        summary["remaining_balance_paise"] = (
            summary["total_income_paise"] - summary["total_expenses_paise"]
        )
        return summary
    except PyMongoError:
        logger.exception("Failed to generate summary report")
        raise HTTPException(status_code=500, detail="Failed to generate report")


@router.get("/by-category")
def get_category_summary():
    try:
        pipeline = [
            {
                "$group": {
                    "_id": "$category",
                    "total": {"$sum": "$amount_paise"},
                }
            },
            {"$sort": {"_id": 1}},
        ]
        results = list(transactions_collection.aggregate(pipeline))
        return [
            {"category": result["_id"], "total_paise": result["total"]}
            for result in results
        ]
    except PyMongoError:
        logger.exception("Failed to generate category report")
        raise HTTPException(status_code=500, detail="Failed to generate report")


@router.get("/monthly")
def get_monthly_summary():
    try:
        pipeline = [
            {
                "$group": {
                    "_id": {
                        "month": {"$substr": ["$transaction_date", 0, 7]},
                        "transaction_type": "$transaction_type",
                    },
                    "total": {"$sum": "$amount_paise"},
                }
            },
            {"$sort": {"_id.month": 1, "_id.transaction_type": 1}},
        ]
        results = list(transactions_collection.aggregate(pipeline))
        return [
            {
                "month": result["_id"]["month"],
                "transaction_type": result["_id"]["transaction_type"],
                "total_paise": result["total"],
            }
            for result in results
        ]
    except PyMongoError:
        logger.exception("Failed to generate monthly report")
        raise HTTPException(status_code=500, detail="Failed to generate report")
