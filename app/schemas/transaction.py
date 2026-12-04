from datetime import date
from enum import Enum

from pydantic import BaseModel, Field


class TransactionType(str, Enum):
    EXPENSE = "expense"
    INCOME = "income"


class Category(str, Enum):
    FOOD = "food"
    TRAVEL = "travel"
    SHOPPING = "shopping"
    BILLS = "bills"
    HEALTH = "health"
    EDUCATION = "education"
    SALARY = "salary"
    OTHER = "other"


class TransactionCreate(BaseModel):
    title: str = Field(min_length=2, max_length=100)
    amount_paise: int = Field(gt=0)
    transaction_type: TransactionType
    category: Category
    description: str = Field(default="", max_length=500)
    transaction_date: date


class TransactionUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=100)
    amount_paise: int | None = Field(default=None, gt=0)
    transaction_type: TransactionType | None = None
    category: Category | None = None
    description: str | None = Field(default=None, max_length=500)
    transaction_date: date | None = None
