# app/main.py
# Entry point of the application
# We now import and register our routers here

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import auth, users        # Import our route files

app = FastAPI(
    title="FinFlow API",
    description="Enterprise Financial Backend Platform",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers — this connects all the endpoints to the app
# auth router handles: /auth/register and /auth/login
# users router handles: /users/me
app.include_router(auth.router)
app.include_router(users.router)

@app.get("/")
async def root():
    return {
        "message": "Welcome to FinFlow API",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "FinFlow API"}