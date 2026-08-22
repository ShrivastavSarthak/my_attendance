from fastapi import APIRouter, Depends, HTTPException
from app.models.user_models import UserSignupModel, Users, UserLoginModel
from  app.core.db import getDb
from sqlalchemy.orm import  Session
import app.core.auth_utils  as auth

router = APIRouter(prefix="/auth")

@router.post("/signup")
def userSignup(user:UserSignupModel, db:Session = Depends(getDb)):
    newUser = Users(
        name = user.name,
        username = user.username,
        age = user.age,
        class_name = user.class_name,
        email = user.email,
        school_id = user.school_id,
        password = auth.hashPassword(user.password),
    ) 
    db.add(newUser)
    db.commit()
    db.refresh(newUser)
    return {
        "message":"Send successful",
        "user":newUser.id
    }

@router.post("/login")
def userLogin(user:UserLoginModel, db:Session = Depends(getDb)):
    findUser = db.query(Users).filter(Users.email == user.email).first()
    
    if not findUser:
        raise HTTPException(
            status_code=404,
            detail="This email is not exist"
        )
    if auth.verifyPassword(user.password, findUser.password):
        token = auth.createAccessToken({
            "sub":str(findUser.id),
            "username": findUser.username
        })
        return {
            "message":"User login successfully",
            "token": token
        }
    raise HTTPException(
        status_code= 400,
        detail= "Wrong credentials"
    )