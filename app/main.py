from fastapi import FastAPI
from app.controllers.auth_controllers import router as auth_router
from app.controllers.attendance_controller import router as attendance_router
import app.models.user_models 
import app.models.attendance_model 
from app.core.db import engine, Base
app = FastAPI()
print(Base.metadata.tables.keys())
Base.metadata.create_all(bind=engine)

app.include_router(auth_router)
app.include_router(attendance_router)

@app.get("/")
def startServer():
    return{
        "message":"server is up!"
    }