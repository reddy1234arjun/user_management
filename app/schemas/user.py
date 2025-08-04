"""
Pydantic schemas for user data validation and serialization with enhanced validation.
"""
import re
from datetime import datetime
from typing import Optional, ClassVar, Any, List
from pydantic import (
    BaseModel, 
    EmailStr, 
    Field, 
    ConfigDict, 
    field_validator, 
    model_validator
)


# Regex patterns for validation
NAME_PATTERN = r"^[a-zA-Z0-9\s\-'.]+$"
PASSWORD_PATTERN = r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$"
HTML_PATTERN = r"<[^>]*>"
REPETITIVE_CHARS_PATTERN = r"(.)\1{3,}"


class UserBase(BaseModel):
    """Base user schema with common fields."""
    name: str = Field(
        ..., 
        min_length=2, 
        max_length=100, 
        description="User's full name (2-100 characters, alphanumeric and basic punctuation)"
    )
    email: EmailStr = Field(
        ..., 
        description="User's email address (must be valid format)"
    )
    
    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        """Validate name format and security."""
        if not isinstance(value, str):
            raise ValueError("Name must be a string")
            
        # Check for valid characters
        if not re.match(NAME_PATTERN, value):
            raise ValueError("Name contains invalid characters")
        
        # Check for HTML/script tags (XSS prevention)
        if re.search(HTML_PATTERN, value):
            raise ValueError("Name cannot contain HTML tags")
        
        # Check for repetitive characters
        if re.search(REPETITIVE_CHARS_PATTERN, value):
            raise ValueError("Name cannot contain excessive repetitive characters")
        
        return value
    
    @field_validator("email")
    @classmethod
    def validate_email_domain(cls, value: str) -> str:
        """Additional email validation beyond format checking."""
        # Email is already validated by EmailStr, but we can add more checks
        if isinstance(value, str) and "@" in value:
            domain = value.split("@")[1].lower()
            
            # Example: Block disposable email domains
            blocked_domains = ["tempmail.com", "throwaway.com", "mailinator.com"]
            if domain in blocked_domains:
                raise ValueError(f"Email domain {domain} is not allowed")
        
        return value


class UserCreate(UserBase):
    """Schema for creating a new user."""
    password: str = Field(
        ..., 
        min_length=8, 
        max_length=100, 
        description="User's password (min 8 chars, must include uppercase, lowercase, number, and special character)"
    )
    
    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, value: str) -> str:
        """Validate password strength."""
        # Check password pattern (uppercase, lowercase, digit, special char)
        if not re.match(PASSWORD_PATTERN, value):
            raise ValueError(
                "Password must be at least 8 characters and include uppercase, "
                "lowercase, number, and special character"
            )
        
        # Check for common passwords
        common_passwords = ["Password123!", "Admin123!", "Qwerty123!"]
        if value in common_passwords:
            raise ValueError("Password is too common")
        
        # Check for repetitive characters
        if re.search(REPETITIVE_CHARS_PATTERN, value):
            raise ValueError("Password cannot contain excessive repetitive characters")
        
        return value
    
    @model_validator(mode="after")
    def check_name_not_in_password(self) -> "UserCreate":
        """Ensure name is not contained in password."""
        name = self.name.lower()
        password = self.password.lower()
        
        # Check if name appears in password
        if len(name) > 3 and name in password:
            raise ValueError("Password cannot contain your name")
        
        return self


class UserUpdate(BaseModel):
    """Schema for updating user information."""
    name: Optional[str] = Field(
        None, 
        min_length=2, 
        max_length=100, 
        description="User's full name (2-100 characters, alphanumeric and basic punctuation)"
    )
    email: Optional[EmailStr] = Field(
        None, 
        description="User's email address (must be valid format)"
    )
    is_active: Optional[bool] = Field(
        None,
        description="User's active status"
    )
    
    @field_validator("name")
    @classmethod
    def validate_name_optional(cls, value: Optional[str]) -> Optional[str]:
        """Validate name field for security and format (optional)."""
        if value is None:
            return value
        
        # Validate name length
        if len(value.strip()) < 2:
            raise ValueError("Name must be at least 2 characters long")
        if len(value) > 100:
            raise ValueError("Name cannot exceed 100 characters")
        
        # Check for HTML/script tags (XSS prevention)
        if re.search(HTML_PATTERN, value):
            raise ValueError("Name cannot contain HTML tags")
        
        # Check for repetitive characters
        if re.search(REPETITIVE_CHARS_PATTERN, value):
            raise ValueError("Name cannot contain excessive repetitive characters")
        
        return value
    
    @field_validator("email")
    @classmethod
    def validate_email_optional(cls, value: Optional[str]) -> Optional[str]:
        """Additional email validation beyond format checking (optional)."""
        if value is None:
            return value
        
        # Email is already validated by EmailStr, but we can add more checks
        if isinstance(value, str) and "@" in value:
            domain = value.split("@")[1].lower()
            
            # Example: Block disposable email domains
            blocked_domains = ["tempmail.com", "throwaway.com", "mailinator.com"]
            if domain in blocked_domains:
                raise ValueError(f"Email domain {domain} is not allowed")
        
        return value
    
    @model_validator(mode="after")
    def check_at_least_one_field(self) -> "UserUpdate":
        """Ensure at least one field is provided for update."""
        if all(v is None for v in [self.name, self.email, self.is_active]):
            raise ValueError("At least one field must be provided for update")
        return self


class UserResponse(BaseModel):
    """Schema for user response (excludes password)."""
    id: int = Field(..., description="User's unique identifier")
    name: str = Field(..., description="User's full name")
    email: EmailStr = Field(..., description="User's email address")
    created_at: datetime = Field(..., description="Account creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    is_active: bool = Field(..., description="User's active status")
    
    model_config = ConfigDict(from_attributes=True)
    
    @field_validator("is_active", mode="before")
    @classmethod
    def convert_is_active(cls, value: Any) -> bool:
        """Convert is_active from integer to boolean."""
        if isinstance(value, int):
            return bool(value)
        return value


class UserLogin(BaseModel):
    """Schema for user login."""
    email: EmailStr = Field(..., description="User's email address")
    password: str = Field(
        ..., 
        min_length=1, 
        description="User's password"
    )
    
    @field_validator("email")
    @classmethod
    def validate_email_domain(cls, value: str) -> str:
        """Additional email validation beyond format checking."""
        # Email is already validated by EmailStr, but we can add more checks
        if isinstance(value, str) and "@" in value:
            domain = value.split("@")[1].lower()
            
            # Example: Block disposable email domains
            blocked_domains = ["tempmail.com", "throwaway.com", "mailinator.com"]
            if domain in blocked_domains:
                raise ValueError(f"Email domain {domain} is not allowed")
        
        return value


class LoginResponse(BaseModel):
    """Schema for login response."""
    status: str = Field(..., description="Login status")
    user_id: Optional[int] = Field(None, description="User ID if login successful")
    message: Optional[str] = Field(None, description="Additional information")
    
    @field_validator("status")
    @classmethod
    def validate_status(cls, value: str) -> str:
        """Validate status value."""
        allowed_values = ["success", "failed"]
        if value not in allowed_values:
            raise ValueError(f"Status must be one of: {', '.join(allowed_values)}")
        return value


class MessageResponse(BaseModel):
    """Schema for simple message responses."""
    message: str = Field(..., description="Response message")
    status: str = Field("success", description="Status of the operation")
    
    @field_validator("message")
    @classmethod
    def validate_message(cls, value: str) -> str:
        """Validate message for security."""
        # Check for HTML/script tags (XSS prevention)
        if re.search(HTML_PATTERN, value):
            raise ValueError("Message cannot contain HTML tags")
        return value


class UserCountResponse(BaseModel):
    """Schema for user count response."""
    count: int = Field(..., ge=0, description="Number of users")
    active_only: bool = Field(..., description="Whether count includes only active users")
    status: str = Field("success", description="Status of the operation")


class UserListResponse(BaseModel):
    """Schema for paginated user list response."""
    users: List[UserResponse] = Field(..., description="List of users")
    total_count: int = Field(..., ge=0, description="Total number of users")
    limit: int = Field(..., ge=1, description="Maximum number of users returned")
    offset: int = Field(..., ge=0, description="Number of users skipped")
    has_more: bool = Field(..., description="Whether there are more users available")


class UserSearchResponse(BaseModel):
    """Schema for user search response."""
    users: List[UserResponse] = Field(..., description="List of matching users")
    search_term: str = Field(..., description="Search term used")
    count: int = Field(..., ge=0, description="Number of results found")
    limit: int = Field(..., ge=1, description="Maximum number of results returned")