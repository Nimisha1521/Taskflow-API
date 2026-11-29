from fastapi import APIRouter, Depends, HTTPException, status  #APIRouter allows us to organize related endpoints separately from main.py.Instead of placing every endpoint inside one large file, we create feature-specific routers.
from sqlalchemy.orm import session

from app.database import get_db
from app.modules.users.schemas import UserCreate, UserResponse, LoginRequest
from app.modules.users.service import UserService
from app.core.security import create_access_token
from app.modules.users.schemas import Token
from app.modules.users.models import User
from app.core.dependencies import get_current_user
from fastapi.security import OAuth2PasswordRequestForm

router = APIRouter(prefix='/auth', tags=['Authentication'])

@router.get("/")
def get_tasks( current_user: User = Depends(get_current_user)):
    return {
        "message": "Authenticated successfully",
        "user_id": current_user.id,
        "user_name": current_user.name
    }
#The Authorize button does not independently authenticate the user. It configures Swagger UI to send authentication credentials with API requests.
#Login endpoint: You visit a bank and prove your identity to obtain an access card.Authorize button: You use that access card to access different facilities in the bank.

@router.post("/register", response_model=UserResponse, status_code= status.HTTP_201_CREATED)
def register_user(user_data: UserCreate, db: session = Depends(get_db)):
    #db: Session = Depends(get_db) This is dependency injection. FastAPI calls get_db(), obtains a database session and provides it to the endpoint. You do not need to manually create a database session inside this function.
    user_service = UserService(db)
    try:
        return user_service.registerUser(user_data)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error)) from error
    #response_model=UserResponse - FastAPI serializes the returned object according to the response schema. The password hash is therefore excluded from the API response.
    #from error is Python's exception chaining mechanism.

@router.post("/login", response_model=Token, status_code=status.HTTP_200_OK)
def login_user(form_data: OAuth2PasswordRequestForm = Depends(), db: session = Depends(get_db)):
    user_service = UserService(db)
    try:
        user = user_service.authenticate_user(form_data.username, form_data.password) #Why username instead of email?OAuth2PasswordRequestForm follows the OAuth2 convention of using a username field. We are using the email address as that username.
        access_token = create_access_token(data={'sub': str(user.id)})
        return {"access_token": access_token, "token_type": "bearer"}
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(error),
            headers={"WWW-Authenticate": "Bearer"},
        ) from error
    #headers={"WWW-Authenticate": "Bearer"} Tells the client that the API uses Bearer Token authentication. This is commonly used with JWT access tokens.
    # from error - Uses Python's exception chaining to preserve the original exception as the cause of the new HTTPException.This helps developers trace the original error during debugging.