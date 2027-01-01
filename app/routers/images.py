# Tool for uploading and deleting files on Cloudinary (cloud image storage)
import cloudinary.uploader

from PIL import Image         # used to inspect image contents
from io import BytesIO        # treats bytes like a file

from fastapi import (
    APIRouter,
    Depends,        
    HTTPException,
    UploadFile,     # Represents a file uploaded by the user
    File            # Says "this input comes from a file upload"
)
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.ORM_models import User_ORM, Post_ORM, Image_ORM
from app.core.dependencies import get_current_user
from app.schemas.image import ImageOut
from app.services.cloudinary_service import delete_from_cloudinary


router = APIRouter(
    prefix="/posts",
    tags=["Post Images"]
)

# Maximum file size: 5 MB, written in bytes
MAX_FILE_SIZE = 5 * 1024 * 1024  

ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}

MAX_IMAGE_PIXELS = 25_000_000     # width x height


def validate_image(content: bytes):

    try:
        # Check format and size first.
        with Image.open(BytesIO(content)) as img:

            if img.format not in ALLOWED_FORMATS:
                raise ValueError("Unsupported image format")
            
            width, height = img.size
            if width * height > MAX_IMAGE_PIXELS:
                raise ValueError("Image dimensions are too large")
            
            # fully decode to catch damaged files
            img.load()  
                
    except ValueError:
        raise          # keep our own error message
    
    except Exception:
        raise ValueError("Invalid or corrupted image")
 
        
        
@router.post("/{post_id}/images", response_model=list[ImageOut])
def upload_images(
    post_id: int,
    files: list[UploadFile] = File(...),   # Uploaded files (... means required)
    db: Session = Depends(get_db),
    current_user: User_ORM = Depends(get_current_user)
):
    # 1. Check post existence.
    post = db.get(Post_ORM, post_id)

    if not post:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )

    # 2. Check ownership.
    if post.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You cannot upload images to this post"
        )

    # 3. Validate number of files.
    # If there are no files, or more than 5 then stop with an error
    if not files or len(files) > 5:
        raise HTTPException(
            status_code=400,
            detail="Upload between 1 and 5 images"
        )
        
    validated_files = []
    # 4. Read and validate every file before uploading anything.
    try:
        for file in files:
            content = file.file.read(MAX_FILE_SIZE + 1)

            if not content:
                raise HTTPException(
                    status_code=400,
                    detail="Empty image"
                )

            if len(content) > MAX_FILE_SIZE:
                raise HTTPException(
                    status_code=400,
                    detail="Each image must be 5 MB or smaller"
                )

            try:
                validate_image(content)

            except ValueError as exc:
                raise HTTPException(
                    status_code=400,
                    detail=str(exc)
                ) from exc

            validated_files.append(content)

    finally:
        for file in files:
            file.file.close()

          
    # 5. Upload images and prepare database records.
    images = []
    public_ids = []
    
    try:
        for content in validated_files:
            result = cloudinary.uploader.upload(
                content,
                folder="connecthub/posts",
                resource_type="image"
            )
            public_ids.append(result["public_id"])

            image = Image_ORM(
                image_url=result["secure_url"],
                public_id=result["public_id"],
                post_id=post.id
            )
            db.add(image)
            images.append(image)

        db.flush()                   # catches most database errors early

    except Exception:
        db.rollback()
        delete_from_cloudinary(public_ids)
        raise

    # 6 Save. If this fails we keep the Cloudinary files, because 
    # an unused file is less harmful than a saved record with a broken link.
    db.commit()

    for image in images:
        db.refresh(image)

    return images


# This will let users remove individual images without deleting their entire post
@router.delete("/{post_id}/images/{image_id}", status_code=204)
def delete_image(
    post_id: int,
    image_id: int,
    db: Session = Depends(get_db),
    current_user: User_ORM = Depends(get_current_user)
):
    # 1. Check the post exists
    post = db.get(Post_ORM, post_id)

    if not post:
        raise HTTPException(404, "Post not found")

    # 2. Check ownership
    if post.owner_id != current_user.id:
        raise HTTPException(403, "You cannot delete images from this post")

    # 3. Check the image exists AND belongs to this post
    image = db.get(Image_ORM, image_id)

    if not image or image.post_id != post.id:
        raise HTTPException(404, "Image not found")

    # 4. Save the ID, then delete from the database
    public_id = image.public_id
    db.delete(image)
    db.commit()

    # 5. Delete the file from Cloudinary
    delete_from_cloudinary([public_id])