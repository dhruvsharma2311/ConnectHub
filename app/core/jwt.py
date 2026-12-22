from datetime import datetime, timedelta, timezone
import jwt
from app.core.config import settings

# a JWT contains 3 parts:- 
# Header -- identifies the algorithm
# payload -- contains claims
# signature -- allows the server to verify integrity.
def create_access_token(user_id: int):

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    
    # sub -- Subject of the token. We store the user's ID here
    # exp -- Expiration timestamp. The token becomes invalid after this time.
    payload = {
        "sub": str(user_id),
        "exp": expire
    }
    
    # JWT payloads are encoded, not encrypted.
    # Anyone possessing a token can generally decode and read its payload
    # Never put passwords or sensitive personal information inside it.
    token = jwt.encode(
        payload,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )

    return token