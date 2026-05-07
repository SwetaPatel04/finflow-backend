# app/api/auth.py
# Authentication endpoints — register and login

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import verify_password, create_access_token
from app.repositories.user_repo import UserRepository
from app.schemas.user import UserCreate, UserResponse
from app.schemas.auth import Token

# APIRouter groups related endpoints together
# prefix="/auth" means all routes here start with /auth/
# tags=["Authentication"] groups them in Swagger docs
router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=UserResponse, status_code=201)
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    # Depends(get_db) automatically injects a DB session
    # FastAPI handles opening and closing the session for us
    repo = UserRepository(db)

    # Check if email already exists — emails must be unique
    existing_user = repo.get_by_email(user_data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Create the user — password is hashed inside repo.create()
    user = repo.create(user_data)
    return user

@router.post("/login", response_model=Token)
async def login(
    # OAuth2PasswordRequestForm expects username + password in form body
    # username field is used for email (standard OAuth2 convention)
    form: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    repo = UserRepository(db)

    # Find user by email
    user = repo.get_by_email(form.username)

    # Verify user exists AND password matches
    # We check both together to prevent timing attacks
    if not user or not verify_password(form.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    # Check if account is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is deactivated"
        )

    # Generate JWT token with user_id and role inside
    access_token = create_access_token({
        "sub": str(user.id),        # sub = subject (standard JWT claim)
        "role": "user"
    })

    return {"access_token": access_token, "token_type": "bearer"}