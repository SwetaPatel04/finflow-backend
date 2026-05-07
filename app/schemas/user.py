# app/schemas/user.py
# Pydantic schemas define the SHAPE of data coming in and going out
# They are different from SQLAlchemy models:
# - SQLAlchemy models = database tables
# - Pydantic schemas = API request/response structure

from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional
from uuid import UUID

# UserCreate = data required when registering a new user
# This is what the API expects in the request body
class UserCreate(BaseModel):
    email: EmailStr                     # EmailStr validates email format automatically
    full_name: str = Field(
        min_length=2,                   # Name must be at least 2 characters
        max_length=100                  # Name can't exceed 100 characters
    )
    password: str = Field(
        min_length=8,                   # Password must be at least 8 characters
        max_length=50
    )

# UserResponse = data returned AFTER creating/fetching a user
# Notice: no password field — we NEVER send passwords back
class UserResponse(BaseModel):
    id: UUID                            # UUID type automatically validates UUID format
    email: str
    full_name: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True          # Allows converting SQLAlchemy model to Pydantic

# UserUpdate = data allowed when updating a user profile
# All fields are Optional — user can update just one field if they want
class UserUpdate(BaseModel):
    full_name: Optional[str] = Field(None, min_length=2, max_length=100)
    password: Optional[str] = Field(None, min_length=8, max_length=50)