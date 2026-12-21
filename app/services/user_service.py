from sqlalchemy.orm import Session
from app.models.ORM_models import User_ORM
from app.schemas.user import UserCreate
from app.core.security import hash_password

# post - create user
def create_user(db: Session, user_data: UserCreate):

    user = User_ORM(
        username=user_data.username,
        email=user_data.email,
        password_hash=hash_password(user_data.password)
    )
    
    # Adds an ORM object to the session
    db.add(user)
    # Commits the transaction
    db.commit()
    # Reloads database-generated values
    db.refresh(user)

    return user


# get - fetch all users 
def get_users(db: Session):
    return db.query(User_ORM).all()

# get{id} - fetch user with id = {id}
def get_user(db: Session, user_id: int):
    return db.query(User_ORM).filter(User_ORM.id == user_id).first()

# delete - delete user 
def delete_user(db: Session, user: User_ORM):
    db.delete(user)
    db.commit()