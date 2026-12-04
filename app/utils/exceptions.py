class TransactionNotFoundError(Exception):
    """Raised when a transaction does not exist."""


class DatabaseOperationError(Exception):
    """Raised when a database operation fails."""
