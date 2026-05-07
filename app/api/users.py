# app/api/users.py
# User management endpoints — get profile, update profile

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import verify_access_token
from app.repositories.user_repo import UserRepository
from app.schemas.user import UserResponse, UserUpdate

router = APIRouter(prefix="/users", tags=["Users"])

# OAuth2PasswordBearer tells FastAPI where to find the token
# tokenUrl = the login endpoint that issues tokens
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

# get_current_user is a dependency used to protect endpoints
# Any endpoint that needs authentication uses Depends(get_current_user)
async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    # Verify and decode the JWT token
    payload = verify_access_token(token)
    user_id = payload.get("sub")

    # Get user from database
    repo = UserRepository(db)
    user = repo.get_by_id(user_id)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user

# GET /users/me — returns the currently logged in user's profile
# Depends(get_current_user) protects this endpoint
# Only users with a valid JWT token can access it
@router.get("/me", response_model=UserResponse)
async def get_my_profile(current_user = Depends(get_current_user)):
    return current_user

# PUT /users/me — update the currently logged in user's profile
@router.put("/me", response_model=UserResponse)
async def update_my_profile(
    updates: UserUpdate,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    repo = UserRepository(db)

    # Build a dict of only the fields that were actually provided
    # exclude_unset=True means fields not sent are ignored
    update_data = updates.model_dump(exclude_unset=True)

    # If password is being updated, hash it first
    if "password" in update_data:
        from app.core.security import hash_password
        update_data["hashed_password"] = hash_password(update_data.pop("password"))

    updated_user = repo.update(current_user, update_data)
    return updated_user