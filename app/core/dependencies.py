from fastapi.security import OAuth2PasswordBearer
from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import session 
from app.database import get_db
from app.core.security import decode_access_token
from app.modules.users.repository import UserRepository

oauth2_scheme = OAuth2PasswordBearer(tokenUrl='/api/v1/auth/login')

def get_current_user(token: str = Depends(oauth2_scheme), db: session = Depends(get_db)):
    credentials_exception = HTTPException(status_code= status.HTTP_401_UNAUTHORIZED, detail='could not validate credentials', headers={'WWW-Authenticate': "Bearer"})
    try: 
        payload = decode_access_token(token)
        user_id = payload.get("sub")
        if user_id is None: 
            raise credentials_exception
        user_id = int(user_id)    #This conversion is necessary because our SQLAlchemy user model uses an integer primary key.
    except ValueError, TypeError : 
        raise credentials_exception

    user_repository = UserRepository(db)
    user = user_repository.get_by_id(user_id)

    if user is None:
        raise credentials_exception
    if not user.is_active:
        raise credentials_exception

    return user 


#Yahan PKCE (Proof Key for Code Excha   nge) ek additional security mechanism hai jo authorization code interception attacks se protection provide karta hai.
#However, there is one integration issue in our current project: - Our existing /login endpoint accepts JSON through LoginRequest. - Swagger's OAuth2 password-flow authorization expects form-encoded credentials.

#pip install python-multipart - this lead the fastapi to process form encoded requests 
