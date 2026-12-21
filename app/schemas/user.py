
from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(min_length=8)


class UserOut(BaseModel):
    id: int
    username: str
    email: EmailStr
    created_at: datetime

    # ConfigDict(from_attributes=True) allows Pydantic to construct
    # response objects directly from SQLAlchemy model attributes.
    model_config = ConfigDict(from_attributes=True)
