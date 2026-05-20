from fastapi import APIRouter,HTTPException,Response,status,Depends
from models.auth_schema import User,BaseResponse,LoginResponse,Register
from services.auth_services import register,login
from core.database import get_db
auth_router=APIRouter(prefix="/auth",tags=['auth'])

@auth_router.post("/register",response_model=BaseResponse,status_code=status.HTTP_201_CREATED)
def register_user(user:Register,response:Response,db=Depends(get_db)):
    """
    Registers a new user.
    Args:
        user: User registration data.
        response: FastAPI response object.
        db: Database session.
    Returns:
        RegisterResponse: Success status and user info.
    """
    try:
        return register(user,response,db)
    except Exception as e:
        raise HTTPException(status_code=400,detail=f"registration failed : {e}")


@auth_router.post("/login",response_model=LoginResponse,status_code=status.HTTP_200_OK)
def login_user(user:User,response:Response,db=Depends(get_db)):
    """
    Purpose: Authenticates user credentials.
    Args:
        user: Login credentials.
        response: FastAPI response object.
        db: Database session.
    Returns:
        LoginResponse: JWT token and success message.
    """
    try:
       return login(user,response,db)
    except Exception as e:
       raise HTTPException(status_code=400,detail=f"Invalid user credential : {e}")

