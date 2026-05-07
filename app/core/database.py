# app/core/database.py
# This file sets up the connection between your FastAPI app
# and your PostgreSQL database
# Every time an API endpoint needs data, it uses this connection

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

# create_engine connects your app to PostgreSQL
# It creates a CONNECTION POOL — a set of ready-made connections
# Instead of opening a new connection for every request (slow),
# it reuses existing connections from the pool (fast)
# pool_pre_ping=True — tests connection before using it
# Prevents errors if PostgreSQL restarted while app was running
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_size=10,               # Keep 10 connections ready at all times
    max_overflow=20             # Allow 20 extra connections under heavy load
)

# SessionLocal is a FACTORY that creates database sessions
# A session = one conversation with the database
# Each API request gets its own session
# When request is done, session closes — connection returns to pool
SessionLocal = sessionmaker(
    autocommit=False,           # We manually commit — safer, we control when data saves
    autoflush=False,            # Don't auto-save pending changes before every query
    bind=engine                 # Use our engine (PostgreSQL connection)
)

# Base is the parent class for ALL your database models
# When you create a User model, Transaction model etc.
# they all inherit from Base
# This is how SQLAlchemy knows which classes are database tables
Base = declarative_base()

# get_db is a DEPENDENCY — FastAPI calls this automatically
# for every endpoint that needs database access
# yield means: give the session to the endpoint, then come back here
# The finally block ALWAYS runs — even if an error occurred
# This guarantees the session is always properly closed
def get_db():
    db = SessionLocal()         # Open a new session
    try:
        yield db                # Give session to the endpoint
    finally:
        db.close()              # Always close when request is done