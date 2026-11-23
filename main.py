from fastapi import Depends,FastAPI,HTTPException,status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer,OAuth2PasswordRequestForm
from pydantic import BaseModel
from datetime import datetime,timedelta
from jose import JWTError,jwt
from passlib.context import CryptContext
from controllers import user_controller,file_controller,test_controller
from models.base import Base
from database import engine
from config import Config



Base.metadata.create_all(bind=engine)

class Token(BaseModel):
    access_token:str
    token_type:str

# class TokenData(BaseModel):
#     username:str

class User(BaseModel):
    username:str
    email:str 
    full_name:str
    disabled:bool

class UserInDB(User):
    hashed_password:str



app=FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=Config.CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)
app.include_router(user_controller.router)
app.include_router(file_controller.router)
app.include_router(test_controller.router)
