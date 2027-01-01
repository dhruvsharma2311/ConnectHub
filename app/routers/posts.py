from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.ORM_models import User_ORM
from app.schemas.post import PostCreate, PostUpdate, PostOut
from app.services import post_service
from app.core.dependencies import get_current_user

import json
from app.services.cache_service import (
    get_cache,
    set_cache,
    delete_cache
)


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
    
    # Clear the cache when data changes (After creating a post)
    delete_cache("posts:all")

    return post


"""before caching

@router.get("/", response_model=list[PostOut])
def get_posts(db: Session = Depends(get_db)):
    return post_service.get_posts(db)
"""
# after caching 
@router.get("/", response_model=list[PostOut])
def get_posts(db: Session = Depends(get_db)):
    cache_key = "posts:all"
    # 1. Check Redis first.
    cached_posts = get_cache(cache_key)

    if cached_posts is not None:
        return json.loads(cached_posts)

    # 2. Cache miss: retrieve from MySQL.
    posts = post_service.get_posts(db)

    # 3. Convert ORM objects into JSON-compatible data.
    response_data = [
        PostOut.model_validate(post).model_dump(mode="json")
        for post in posts
    ]

    # 4. Store in Redis for 60 seconds.
    set_cache(
        cache_key,
        json.dumps(response_data),
        ttl=60
    )
    return response_data


""" before caching 

@router.get("/{post_id}", response_model=PostOut)
def get_post(post_id: int, db: Session = Depends(get_db)):

    post = post_service.get_post(db, post_id)
    
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    return post
"""
# after caching 
@router.get("/{post_id}", response_model=PostOut)
def get_post(post_id: int, db: Session = Depends(get_db)):

    cache_key = f"post:{post_id}"
    cached_post = get_cache(cache_key)

    if cached_post is not None:
        return json.loads(cached_post)

    post = post_service.get_post(db, post_id)

    if not post:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )

    response_data = PostOut.model_validate(post).model_dump(mode="json")

    set_cache(
        cache_key,
        json.dumps(response_data),
        ttl=60
    )

    return response_data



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
        
    updated_post = post_service.update_post(
        db,
        post,
        post_data
    )

    # Clear the cache when data changes (After updating a post)
    delete_cache(
        "posts:all",
        f"post:{post_id}"
    )
    
    return updated_post


@router.delete("/{post_id}", status_code=204)
def delete_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: User_ORM = Depends(get_current_user)
):

    # 1. Find post
    post = post_service.get_post(db, post_id)

    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    # 2. Authorization check - Verify ownership
    if post.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to delete this post"
        )

    post_service.delete_post(db, post)
    
    # Clear the cache when data changes (After deleting a post)
    delete_cache(
        "posts:all",
        f"post:{post_id}"
    )

    return None