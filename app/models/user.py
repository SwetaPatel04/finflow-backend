# app/models/user.py
# This class represents the 'users' TABLE in PostgreSQL
# Each attribute = one column in the table
# SQLAlchemy will create this table based on this class

from sqlalchemy import Column, String, Boolean, DateTime
from sqlalchemy.dialects.postgresql import UUID
import uuid
from datetime import datetime
from app.core.database import Base

# User class inherits from Base
# This tells SQLAlchemy: "this class is a database table"
class User(Base):
    __tablename__ = "users"     # Actual table name in PostgreSQL

    # UUID = Universally Unique Identifier
    # Better than auto-increment integers because:
    # - Harder to guess (security)
    # - Unique across all servers (scalability)
    # Example: "550e8400-e29b-41d4-a716-446655440000"
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4      # Auto-generates a new UUID for each user
    )

    # unique=True means no two users can have same email
    # nullable=False means email is REQUIRED — can't be empty
    # index=True creates a database index on this column
    # Index = like a book's index — makes searching by email very fast
    email = Column(String(255), unique=True, nullable=False, index=True)

    full_name = Column(String(100), nullable=False)

    # NEVER store plain text passwords
    # We store the bcrypt HASH of the password
    # Example: "mypassword" → "$2b$12$KIXBp7..."
    hashed_password = Column(String(255), nullable=False)

    # is_active lets you disable accounts without deleting them
    # Deleted data is hard to recover — deactivating is safer
    is_active = Column(Boolean, default=True)

    # Timestamps — always useful for debugging and auditing
    # When was this account created? When was it last updated?
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow    # Automatically updates when record changes
    )

    # __repr__ = how Python displays this object in terminal/logs
    # Helpful for debugging
    def __repr__(self):
        return f"<User {self.email}>"