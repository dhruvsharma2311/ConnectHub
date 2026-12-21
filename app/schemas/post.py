
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

# PostCreate: What the client must provide when creating a post.
class PostCreate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    content: str = Field(min_length=1)
    owner_id: int

# PostUpdate: What the client can modify.
class PostUpdate(BaseModel):
    title: str | None = Field(default=None, max_length=200)
    content: str | None = None


# PostOut: What the API returns.
class PostOut(BaseModel):
    id: int
    title: str
    content: str
    owner_id: int
    created_at: datetime

    # ConfigDict(from_attributes=True) allows Pydantic to construct 
    # response objects directly from SQLAlchemy model attributes.
    model_config = ConfigDict(from_attributes=True)
