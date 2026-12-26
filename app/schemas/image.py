from pydantic import BaseModel, ConfigDict

class ImageOut(BaseModel):

    id: int
    image_url: str
    post_id: int

    model_config = ConfigDict(from_attributes=True)