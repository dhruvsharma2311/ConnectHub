from pydantic import BaseModel

# This defines the response format returned after successful login
class Token(BaseModel):
    access_token: str
    token_type: str