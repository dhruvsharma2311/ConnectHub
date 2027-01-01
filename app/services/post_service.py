from sqlalchemy.orm import Session

from app.models.ORM_models import Post_ORM
from app.schemas.post import PostCreate, PostUpdate
from app.services.cloudinary_service import delete_from_cloudinary


# post - create a post
def create_post(
    db: Session,
    post_data: PostCreate,
    owner_id: int
):

    post = Post_ORM(
        **post_data.model_dump(),
        owner_id=owner_id
    )

    db.add(post)
    db.commit()
    db.refresh(post)

    return post


# get - fetch all posts
def get_posts(db: Session):
    return db.query(Post_ORM).all()


# get{id} - fetch post with id = {id}
def get_post(db: Session, post_id: int):
    return db.query(Post_ORM).filter(Post_ORM.id == post_id).first()


# patch - partial update the post 
def update_post(db: Session, post: Post_ORM, post_data: PostUpdate):

    # Only includes fields the client actually supplied during an update.
    # This helps implement partial updates.
    update_data = post_data.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(post, key, value)

    db.commit()
    db.refresh(post)

    return post

"""
# delete - delete a post
def delete_post(db: Session, post: Post_ORM):

    db.delete(post)
    db.commit()  
"""

# delete - delete a post and its images
def delete_post(db: Session, post: Post_ORM):
    # 1. Save the IDs before the rows are deleted
    public_ids = [image.public_id for image in post.images]

    # 2. Delete the post from MySQL(cascade also deletes its image rows)
    db.delete(post)
    db.commit()

    # 3. Delete the files from Cloudinary
    delete_from_cloudinary(public_ids)