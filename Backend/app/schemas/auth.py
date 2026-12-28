
"""
SOGR - Authentication Schemas
Defines request and response structures for authentication.
"""

from pydantic import BaseModel, EmailStr, Field


# User registration request
class UserRegister(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    region_id: int | None = None


# User login request
class UserLogin(BaseModel):
    username: str
    password: str


# JWT token response
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# Public user information
class UserResponse(BaseModel):
    id: int
    full_name: str
    username: str
    email: EmailStr
    role: str
    region_id: int | None
    is_active: bool

    model_config = {"from_attributes": True}
