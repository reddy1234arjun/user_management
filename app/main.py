"""
Main FastAPI application.
"""
import logging
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from app.core.config import settings
from app.core.lifespan import lifespan_context
from app.routers import users
from app.utils.exceptions import (
    UserNotFoundError, UserAlreadyExistsError, InvalidCredentialsError,
    DatabaseError, ValidationError,
    user_not_found_handler, user_already_exists_handler, 
    invalid_credentials_handler, database_error_handler,
    validation_error_handler, validation_exception_handler,
    general_exception_handler, create_error_response
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Create FastAPI application
app = FastAPI(
    title="User Management API",
    description="A refactored user management system built with FastAPI",
    version="3.0.0",
    lifespan=lifespan_context
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(users.router)

# Add exception handlers
app.add_exception_handler(UserNotFoundError, user_not_found_handler)
app.add_exception_handler(UserAlreadyExistsError, user_already_exists_handler)
app.add_exception_handler(InvalidCredentialsError, invalid_credentials_handler)
app.add_exception_handler(DatabaseError, database_error_handler)
app.add_exception_handler(ValidationError, validation_error_handler)
app.add_exception_handler(ValueError, validation_exception_handler)
app.add_exception_handler(Exception, general_exception_handler)


# Handle Pydantic validation errors
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle Pydantic validation errors."""
    errors = exc.errors()
    error_messages = []
    
    for error in errors:
        error_messages.append({
            "field": ".".join(str(loc) for loc in error["loc"] if loc != "body"),
            "message": error["msg"],
            "type": error["type"]
        })
    
    logger.warning(f"Validation error: {error_messages}")
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=create_error_response(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            message="Validation error",
            details=error_messages
        )
    )


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "version": "3.0.0"}


# Legacy endpoint compatibility (redirect to new API)
@app.get("/")
async def legacy_health_check():
    """Legacy health check endpoint for backward compatibility."""
    return {"message": "User Management System"}


@app.get("/users")
async def legacy_get_users():
    """Legacy endpoint - redirects to new API."""
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/api/v1/users", status_code=301)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.app_debug
    )