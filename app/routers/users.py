
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database.database import get_db
from app.schemas.user import UserCreate, UserOut
from app.services import user_service

# prefix="/users" means all routes begin with /users.
# tags=["Users"] groups endpoints in Swagger.
router = APIRouter(prefix="/users", tags=["Users"])


# response_model=UserOut --> controls the response structure.
@router.post("/", response_model=UserOut, status_code=201)
def create_user(user_data: UserCreate, db: Session = Depends(get_db)):

    try:
        return user_service.create_user(db, user_data)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Username or email already exists"
        )


@router.get("/", response_model=list[UserOut])
def get_users(db: Session = Depends(get_db)):
    return user_service.get_users(db)


@router.get("/{user_id}", response_model=UserOut)
def get_user(user_id: int, db: Session = Depends(get_db)):

    user = user_service.get_user(db, user_id)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return user


@router.delete("/{user_id}", status_code=204)
def delete_user(user_id: int, db: Session = Depends(get_db)):

    user = user_service.get_user(db, user_id)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user_service.delete_user(db, user)
