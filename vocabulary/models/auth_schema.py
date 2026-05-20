from pydantic import BaseModel
from typing import Optional

class User(BaseModel): 
   username:str
   password:str

class Register(User):
   name:str

class BaseResponse(BaseModel):
   status_code:int
   success:bool
   message:Optional[str]=""
   error:Optional[str]=""

class LoginResponse(BaseResponse):
   token:Optional[str]=""

