import os

from dotenv import load_dotenv

load_dotenv()

APP_NAME = os.getenv("APP_NAME", "Personal Expense Tracker")
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "personal_expense_tracker")
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
