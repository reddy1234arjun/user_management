"""
Custom exception classes and handlers.
"""
from fastapi import HTTPException, Request, status
from fastapi.responses import JSONResponse
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


class UserNotFoundError(Exception):
    """Raised when a user is not found."""
    pass


class UserAlreadyExistsError(Exception):
    """Raised when trying to create a user that already exists."""
    pass


class InvalidCredentialsError(Exception):
    """Raised when authentication fails."""
    pass


class DatabaseError(Exception):
    """Raised when a database operation fails."""
    pass


class ValidationError(Exception):
    """Raised for custom validation errors."""
    def __init__(self, message: str, field: Optional[str] = None):
        self.message = message
        self.field = field
        super().__init__(message)


def create_error_response(
    status_code: int, 
    message: str, 
    details: Optional[str] = None,
    field: Optional[str] = None
) -> Dict[str, Any]:
    """Create a standardized error response."""
    response = {
        "status": "error",
        "message": message
    }
    
    if details:
        response["details"] = details
    
    if field:
        response["field"] = field
    
    return response


async def user_not_found_handler(request: Request, exc: UserNotFoundError):
    """Handle UserNotFoundError exceptions."""
    logger.warning(f"User not found: {exc}")
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content=create_error_response(
            status_code=status.HTTP_404_NOT_FOUND,
            message="User not found"
        )
    )


async def user_already_exists_handler(request: Request, exc: UserAlreadyExistsError):
    """Handle UserAlreadyExistsError exceptions."""
    logger.warning(f"User already exists: {exc}")
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content=create_error_response(
            status_code=status.HTTP_409_CONFLICT,
            message="User with this email already exists"
        )
    )


async def invalid_credentials_handler(request: Request, exc: InvalidCredentialsError):
    """Handle InvalidCredentialsError exceptions."""
    logger.warning(f"Invalid credentials: {exc}")
    return JSONResponse(
        status_code=status.HTTP_401_UNAUTHORIZED,
        content=create_error_response(
            status_code=status.HTTP_401_UNAUTHORIZED,
            message="Invalid credentials"
        )
    )


async def database_error_handler(request: Request, exc: DatabaseError):
    """Handle DatabaseError exceptions."""
    logger.error(f"Database error: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=create_error_response(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            message="Database operation failed",
            details=str(exc) if str(exc) else None
        )
    )


async def validation_error_handler(request: Request, exc: ValidationError):
    """Handle ValidationError exceptions."""
    logger.error(f"Validation error: {exc}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=create_error_response(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            message=exc.message,
            field=exc.field
        )
    )


async def validation_exception_handler(request: Request, exc: Exception):
    """Handle validation errors."""
    logger.error(f"Validation error: {exc}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=create_error_response(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            message="Validation error",
            details=str(exc)
        )
    )


async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions."""
    logger.error(f"Unexpected error: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=create_error_response(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            message="Internal server error"
        )
    )