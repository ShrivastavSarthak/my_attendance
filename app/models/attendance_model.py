from sqlalchemy import Column, Integer, String, Date, DateTime, ForeignKey
from datetime import datetime, date
from app.core.db import Base


class Attendance(Base):
    __tablename__ = "attendance"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable= False,
        index= True
    )
    attendance_date = Column(
        Date,
        default= date.today,
        nullable= False
    )
    check_in = Column(
        DateTime,
        default= datetime.utcnow,
        nullable=False
    )
    status = Column(
        String,
        default="present",
        nullable= False
    )
