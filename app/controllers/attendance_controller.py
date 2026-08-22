import cv2
import numpy  as np
import insightface
from sqlalchemy import  select
from sqlalchemy.orm import  Session
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from  app.core.db import getDb
from app.models.user_models import Users
from app.models.attendance_model import Attendance
from datetime import date
router = APIRouter(prefix="/face")

face_app = insightface.app.FaceAnalysis(
    name="buffalo_l"
)

face_app.prepare(ctx_id=-1)


@router.post("/register/{user_id}")
async def register_face(
    user_id:int,
    image:UploadFile=File(...),
    db:Session = Depends(getDb)
    ):
    
    user = db.query(Users).filter(Users.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=401,
            detail= "User not exist"
        )
    
    content = await image.read()
    img_array = np.frombuffer(content,np.uint8)
    frame = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
    if frame is None:
        raise HTTPException(
            status_code=400,
            detail= "Invalid image"
        )
    faces = face_app.get(frame)
    if len(faces) == 0:
        raise HTTPException(
            status_code=400,
            detail= "No face detect"
        )
    if len(faces)>1:
        raise HTTPException(
            status_code=400,
            detail="Multiple face detected"
        )
    face = faces[0]
    
    embedding = face.embedding
    user.face_embedding =  embedding
    
    db.commit()
    db.refresh(user)
    return {
        "message":"Face detected successfully",
        "userId":user_id
    }


@router.post("/mark")
async def mark_attendance(
    image: UploadFile = File(...),
    db:Session = Depends(getDb) 
):
    contents = await image.read()
    image_array = np.frombuffer(
        contents,
        np.uint8
    ) 
    frame = cv2.imdecode(
        image_array,cv2.IMREAD_COLOR
    )
    
    if frame is None:
        raise HTTPException(
            status_code=400,
            detail="Invalid image"
        )
    faces = face_app.get(frame)
    if len(faces) == 0:
        raise HTTPException(
            status_code=400,
            detail="No face detected"
        )
    if len(faces)>1:
        raise HTTPException(
            status_code=400,
            detail="Too many faces detected"
        )
    
    embedding = faces[0].embedding
    embedding = embedding/np.linalg.norm(embedding)
    embedding = embedding.tolist()
    result = db.execute(
        select(Users).where(Users.face_embedding.is_not(None)).order_by(
            Users.face_embedding.cosine_distance(
                embedding
            )
        ).limit(1)
    )
    
    user = result.scalar_one_or_none()
    if user is None:
        raise HTTPException(
            status_code=400,
            detail="Face not found"
        )
    distance_result = db.execute(
        select(
            Users.face_embedding.cosine_distance(
                embedding
            )
        ).where(
            Users.id == user.id
        )
    )
    
    distance = distance_result.scalar_one()
    similarity = 1-distance
    THRESHOLD = 0.5
    
    if similarity<THRESHOLD:
        raise HTTPException(
            status_code=400,
            detail="Face not recognize"
        )
    existing = db.query(Attendance).filter(
        Attendance.user_id == user.id,
        Attendance.attendance_date == date.today()
    ).first()
    if existing:
        return {
            "message":"Attendance already noted",
            "user_id":user.id,
            "name":user.name,
            "similarity":similarity
        }
    attendance = Attendance(
        user_id = user.id,
        status = "present"
    )
    db.add(attendance)
    db.commit()
    db.refresh(attendance)

    return {
        "message":"Attendance noted",
        "user_id":user.id,
        "name": user.name,
        "similarity": similarity,
        "attendance": attendance.id
    }