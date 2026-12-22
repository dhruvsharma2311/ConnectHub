from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.ORM_models import User_ORM
from app.core.security import verify_password


def authenticate_user(db: Session, username: str, password: str):

    statement = select(User_ORM).where(
        User_ORM.username == username
    )

    user = db.scalar(statement)

    if not user:
        return None

    if not verify_password(password, user.password_hash):
        return None

    return user