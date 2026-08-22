from sqlalchemy import Column, Integer, String
from pydantic import BaseModel, EmailStr, Field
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