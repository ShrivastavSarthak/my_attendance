from sqlalchemy import Column, Integer, String
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from pgvector.sqlalchemy import Vector
from app.core.db import Base



class Users(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index= True)
    name = Column(String, nullable=False)
    username = Column(String, unique=True, nullable=False, index=True)
    age= Column(Integer)
    class_name = Column(String)
    email = Column(String,unique=True, nullable=False, index=True)
    school_id = Column(String, unique=True)
    password = Column(String, nullable=False)
    face_embedding = Column(Vector(512))
    is_face_added = Column(default=False)



class UserResponseModel(BaseModel):
    name:str 
    username:str  
    age:int 
    class_name:str 
    email:str
    school_id:str
    is_face_added:bool
    model_config = ConfigDict(from_attributes=True)

class userGetModel(BaseModel):
    user: UserResponseModel
    message: str

class UserSignupModel(BaseModel):
    name:str = Field(min_length=2, max_length=30)
    username:str = Field(min_length=2, max_length=20)
    age:int = Field(gt=2, lt=50)
    class_name:str = Field(min_length=1, max_length=30)
    email:EmailStr
    school_id:str = Field(min_length=1)
    password:str = Field(min_length=8)

class UserLoginModel(BaseModel):
    email:EmailStr
    password:str = Field(min_length=8)