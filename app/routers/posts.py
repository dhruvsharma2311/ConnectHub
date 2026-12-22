from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.ORM_models import User_ORM
from app.schemas.post import PostCreate, PostUpdate, PostOut
from app.services import post_service
from app.core.dependencies import get_current_user


router = APIRouter(prefix="/posts", tags=["Posts"])


@router.post("/", response_model=PostOut, status_code=201)
def create_post(
    post_data: PostCreate,
    db: Session = Depends(get_db),
    current_user: User_ORM = Depends(get_current_user)
):

    post = post_service.create_post(
        db,
        post_data,
        current_user.id
    )

    return post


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
    db: Session = Depends(get_db),
    current_user: User_ORM = Depends(get_current_user)
):

    post = post_service.get_post(db, post_id)

    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    # Authorization check 
    if post.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to update this post"
        )

    return post_service.update_post(db, post, post_data)


@router.delete("/{post_id}", status_code=204)
def delete_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: User_ORM = Depends(get_current_user)
):

    post = post_service.get_post(db, post_id)

    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    # Authorization check 
    if post.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to delete this post"
        )

    post_service.delete_post(db, post)

    return None