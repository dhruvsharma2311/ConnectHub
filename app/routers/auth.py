from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.services.auth_service import authenticate_user
from app.core.jwt import create_access_token
from app.schemas.auth import Token
from app.core.rate_limiter import limit_login


router = APIRouter(prefix="/auth", tags=["Authentication"])


# limit_login runs BEFORE the login function.
# If it raises 429, the login code never runs.
@router.post("/login", response_model=Token, dependencies=[Depends(limit_login)])
def login(
    credentials: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):

    user = authenticate_user(
        db,
        credentials.username,
        credentials.password
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )

    access_token = create_access_token(user.id)

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }