
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.ORM_models import User_ORM
from app.schemas.post import PostCreate, PostUpdate, PostOut
from app.services import post_service

# prefix="/posts" means all routes begin with /posts.
# tags=["Posts"] groups endpoints in Swagger.
router = APIRouter(prefix="/posts", tags=["Posts"])


# response_model=PostOut --> controls the response structure.
@router.post("/", response_model=PostOut, status_code=201)
def create_post(post_data: PostCreate, db: Session = Depends(get_db)):

    owner = db.get(User_ORM, post_data.owner_id)

    if not owner:
        raise HTTPException(status_code=404, detail="User not found")

    return post_service.create_post(db, post_data)


@router.get("/", response_model=list[PostOut])
def get_posts(db: Session = Depends(get_db)):
    return post_service.get_posts(db)


@router.get("/{post_id}", response_model=PostOut)
def get_post(post_id: int, db: Session = Depends(get_db)):

    post = post_service.get_post(db, post_id)

    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    return post


@router.patch("/{post_id}", response_model=PostOut)
def update_post(
    post_id: int,
    post_data: PostUpdate,
    db: Session = Depends(get_db)
):

    post = post_service.get_post(db, post_id)

    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    return post_service.update_post(db, post, post_data)


@router.delete("/{post_id}", status_code=204)
def delete_post(post_id: int, db: Session = Depends(get_db)):

    post = post_service.get_post(db, post_id)

    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    post_service.delete_post(db, post)
