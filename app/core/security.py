# app/core/security.py
# This file handles ALL security-related functions
# Password hashing, JWT token creation and verification

from passlib.context import CryptContext
from datetime import datetime, timedelta
from jose import jwt, JWTError
from app.core.config import settings
from fastapi import HTTPException, status

# CryptContext handles password hashing using bcrypt
# bcrypt is intentionally SLOW — makes brute force attacks take years
# deprecated="auto" means old hashing schemes are automatically upgraded
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(plain_password: str) -> str:
    # Converts plain password into a secure hash
    # Example: "mypassword123" → "$2b$12$KIXBp7nPy8..."
    # The hash is different every time even for same password (salt)
    return pwd_context.hash(plain_password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    # Safely compares entered password against stored hash
    # Returns True if they match, False if they don't
    # NEVER compare passwords with == operator
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict) -> str:
    # JWT = JSON Web Token
    # It's a signed string with 3 parts: header.payload.signature
    # Server signs it with SECRET_KEY — only server can verify it
    # Client stores it and sends it with every request
    to_encode = data.copy()

    # Token expires after ACCESS_TOKEN_EXPIRE minutes
    # After expiry, user must login again to get a new token
    expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE)
    to_encode.update({"exp": expire})

    # Encode the token with our secret key using HS256 algorithm
    # HS256 = HMAC with SHA-256 — fast and secure for JWTs
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm="HS256"
    )
    return encoded_jwt

def verify_access_token(token: str) -> dict:
    # Verifies the token is valid and not expired
    # Returns the payload (data stored inside the token)
    # Raises an exception if token is invalid or expired
    try:
        # Decode and verify the token using our secret key
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=["HS256"]
        )
        # Extract user_id from payload
        # "sub" = subject — standard JWT claim for user identifier
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )
        return payload
    except JWTError:
        # Token is invalid, tampered with, or expired
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token is invalid or expired"
        )