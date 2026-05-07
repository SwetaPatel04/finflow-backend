# app/repositories/user_repo.py
# Repository pattern: all DATABASE QUERIES for users live here
# This separates database logic from business logic
# If you switch from PostgreSQL to MongoDB later,
# you only change this file — nothing else

from sqlalchemy.orm import Session
from app.models.user import User
from app.schemas.user import UserCreate
from app.core.security import hash_password
from typing import Optional
import uuid

class UserRepository:
    def __init__(self, db: Session):
        # db = the database session injected by FastAPI
        # Every method uses this same session
        self.db = db

    def get_by_email(self, email: str) -> Optional[User]:
        # Query database for user with matching email
        # .first() returns the first result or None if not found
        return self.db.query(User).filter(User.email == email).first()

    def get_by_id(self, user_id: str) -> Optional[User]:
        # Query database for user with matching UUID
        return self.db.query(User).filter(User.id == user_id).first()

    def create(self, user_data: UserCreate) -> User:
        # Create a new User object (not saved to DB yet)
        new_user = User(
            email=user_data.email,
            full_name=user_data.full_name,
            # Hash the password before saving — NEVER store plain text
            hashed_password=hash_password(user_data.password)
        )
        self.db.add(new_user)       # Stage the new user for saving
        self.db.commit()            # Actually save to PostgreSQL
        self.db.refresh(new_user)   # Reload from DB to get generated fields (id, created_at)
        return new_user

    def get_all(self, skip: int = 0, limit: int = 10):
        # Get all users with pagination
        # skip = how many records to skip (for page 2: skip=10)
        # limit = how many records to return per page
        return self.db.query(User).offset(skip).limit(limit).all()

    def update(self, user: User, updates: dict) -> User:
        # Update only the fields provided in updates dict
        for field, value in updates.items():
            setattr(user, field, value)     # Dynamically set each field
        self.db.commit()
        self.db.refresh(user)
        return user

    def delete(self, user: User) -> None:
        # Soft delete — just deactivate instead of removing from DB
        # This preserves transaction history linked to this user
        user.is_active = False
        self.db.commit()