from sqlalchemy import Column, Integer, String, Time, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from sqlalchemy import Column, Integer, String, Time, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class AdminDB(Base):
    __tablename__ = "admins"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    role = Column(String, default="admin")


class GroupDB(Base):
    __tablename__ = "groups"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    course = Column(Integer)
    timetable = relationship("TimetableDB", back_populates="group")


class TeacherDB(Base):
    __tablename__ = "teachers"
    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, index=True)
    department = Column(String, nullable=True)
    timetable = relationship("TimetableDB", back_populates="teacher")


class SubjectDB(Base):
    __tablename__ = "subjects"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    timetable = relationship("TimetableDB", back_populates="subject")


class TimetableDB(Base):
    __tablename__ = "timetable"
    id = Column(Integer, primary_key=True, index=True)
    group_id = Column(Integer, ForeignKey("groups.id"))
    teacher_id = Column(Integer, ForeignKey("teachers.id"))
    subject_id = Column(Integer, ForeignKey("subjects.id"))
    classroom = Column(String)
    day_of_week = Column(Integer)
    week_number = Column(Integer)
    lesson_number = Column(Integer)
    start_time = Column(Time)
    end_time = Column(Time)

    group = relationship("GroupDB", back_populates="timetable")
    teacher = relationship("TeacherDB", back_populates="timetable")
    subject = relationship("SubjectDB", back_populates="timetable")


class NewsDB(Base):
    __tablename__ = "news"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    content = Column(String)
    image_url = Column(String, nullable=True)
    published_at = Column(DateTime, default=datetime.utcnow)
    is_published = Column(Integer, default=1)


class PageDB(Base):
    __tablename__ = "pages"
    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String, unique=True, index=True)
    title = Column(String)
    content = Column(String)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class DocumentDB(Base):
    __tablename__ = "documents"
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, index=True)
    object_name = Column(String, unique=True)
    content_type = Column(String)
    size = Column(Integer, default=0)
    category = Column(String, default="general")
    is_verified = Column(Integer, default=0)
    pages = Column(Integer, nullable=True)
    pdf_author = Column(String, nullable=True)
    uploaded_by = Column(String, nullable=True)
    uploaded_at = Column(DateTime, default=datetime.utcnow)
