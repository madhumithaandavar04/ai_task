import sqlite3
from fastapi import status,HTTPException
from datetime import datetime,timedelta,timezone
import bcrypt
from utils.custom_response import create_response
from core.queries import CREATE_USER,GET_USER_BY_USERNAME
from jose import JWTError,jwt
from config import settings

JWT_SECRET=settings.jwt_secret
JWT_TOKEN_EXPIRE=settings.jwt_token_expire

def register(user,response,db:sqlite3.Connection):
        """
        Register a new user.
        
        Args:
            user: The user schema containing name, username, and password.
            response: FastAPI response object to set status codes.
            db: SQLite connection instance.
            
        Returns:
            dict: A success message or an error if the user already exists.
        """
        cursor=db.cursor()
        cursor.execute(GET_USER_BY_USERNAME,(user.username,))
        existingUser=cursor.fetchone()
        if existingUser:
            response.status_code=status.HTTP_409_CONFLICT
            return create_response(status_code=status.HTTP_409_CONFLICT,success=False,error="User already exist")
        hashed_password=hash_password(user.password)
        cursor.execute(CREATE_USER,(user.name,user.username,hashed_password))
        db.commit()
        return create_response(
               status_code=201,
               success=True,
               message="User registered successfully")

def login(user,response,db:sqlite3.Connection):
        """
        Authenticates a user and returns a JWT token.
        
        Args:
            user: The login schema containing username and password.
            response: FastAPI response object.
            db: SQLite connection instance.
            
        Returns:
            dict: Success message with JWT token or error details.
        """
        cursor=db.cursor()
        cursor.execute(GET_USER_BY_USERNAME,(user.username,))
        user_credential=cursor.fetchone()
        if not user_credential:
                response.status_code=status.HTTP_401_UNAUTHORIZED
                return create_response(status_code=status.HTTP_401_UNAUTHORIZED,success=False,error="User doesn't exist")
        correct_password=bcrypt.checkpw(user.password.encode('utf-8'),user_credential["password"])
        if correct_password:
            token=create_token(user.username)
            return create_response(status_code=200,success=True,message="Logged in successfully",token=token)
        else:
            response.status_code=status.HTTP_401_UNAUTHORIZED
            return create_response(status_code=status.HTTP_401_UNAUTHORIZED,success=False,error="Invalid password")


def create_token(name:str):
   """
    Generates a JWT access token for a specific user.
    
    Args:
        name: The username to be encoded in the token payload.
        
    Returns:
        str: Encoded JWT token.
    """
   expire=datetime.now(timezone.utc)+timedelta(minutes=JWT_TOKEN_EXPIRE)
   payload={"name":name,"exp":expire.timestamp()}
   token = jwt.encode(payload,JWT_SECRET,algorithm="HS256")
   return token
    
def verify_token(token:str):
    """
    Decodes and validates a JWT token.
    
    Args:
        token: The JWT string to verify.
        
    Returns:
        str: The username extracted from the token.
        
    Raises:
        HTTPException: If the token is invalid or expired.
    """
    try:
      payload=jwt.decode(token,JWT_SECRET,algorithms=["HS256"])
      name= payload.get("name")
      if name is None:
            raise HTTPException(status_code=401,
    detail=f"Token missing user info")
      return name
    except JWTError:
       raise HTTPException(status_code=401,
    detail=f"Invalid token"
    )

def hash_password(password:str)->str:
    salt=bcrypt.gensalt()
    hashed_password=bcrypt.hashpw(password.encode('utf-8'),salt)
    return hashed_password
