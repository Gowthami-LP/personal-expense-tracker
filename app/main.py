from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

from app.config import APP_NAME, APP_VERSION
from app.database.connection import check_database_connection
from app.routes.report_routes import router as report_router
from app.routes.transaction_routes import router as transaction_router
from app.utils.logging_config import logger

app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description="Backend API for managing personal income and expenses",
)

app.include_router(transaction_router)
app.include_router(report_router)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unexpected error on %s", request.url.path)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "message": "Something went wrong",
        },
    )


@app.get("/", tags=["Root"])
def root():
    return {"message": "Welcome to Personal Expense Tracker API"}


@app.get("/health", tags=["Health"])
def health_check():
    database_status = check_database_connection()
    if not database_status:
        raise HTTPException(
            status_code=503,
            detail="Database is unavailable",
        )
    return {
        "status": "healthy",
        "database": "connected",
        "app": APP_NAME,
        "version": APP_VERSION,
    }
