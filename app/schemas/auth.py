# app/schemas/auth.py
# Schemas for authentication requests and responses

from pydantic import BaseModel

# Token = what we return after successful login
# access_token = the JWT string the client must store
# token_type = always "bearer" — standard HTTP auth type
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

# TokenData = data we extract FROM a JWT token
# after verifying and decoding it
class TokenData(BaseModel):
    user_id: str
    role: str