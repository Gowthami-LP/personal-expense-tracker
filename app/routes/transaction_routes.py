from datetime import date

from fastapi import APIRouter, HTTPException, status

from app.schemas.transaction import TransactionCreate, TransactionUpdate
from app.services.transaction_service import (
    create_transaction,
    delete_transaction,
    get_all_transactions,
    get_transaction_by_id,
    update_transaction,
)
from app.utils.exceptions import DatabaseOperationError, TransactionNotFoundError

router = APIRouter(prefix="/transactions", tags=["Transactions"])


@router.post("/", status_code=status.HTTP_201_CREATED)
def add_transaction(transaction: TransactionCreate):
    try:
        data = transaction.model_dump(mode="python")
        return create_transaction(data)
    except DatabaseOperationError as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.get("/filter")
def filter_transactions(
    category: str | None = None,
    transaction_type: str | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
):
    try:
        return get_all_transactions(
            category=category,
            transaction_type=transaction_type,
            start_date=start_date,
            end_date=end_date,
        )
    except DatabaseOperationError as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.get("/")
def list_transactions():
    try:
        return get_all_transactions()
    except DatabaseOperationError as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.get("/{transaction_id}")
def get_transaction(transaction_id: str):
    try:
        return get_transaction_by_id(transaction_id)
    except TransactionNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except DatabaseOperationError as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.put("/{transaction_id}")
def update_transaction_route(transaction_id: str, transaction: TransactionUpdate):
    try:
        data = transaction.model_dump(exclude_unset=True, mode="python")
        return update_transaction(transaction_id, data)
    except TransactionNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except DatabaseOperationError as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.delete("/{transaction_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_transaction(transaction_id: str):
    try:
        delete_transaction(transaction_id)
        return
    except TransactionNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except DatabaseOperationError as error:
        raise HTTPException(status_code=500, detail=str(error))
