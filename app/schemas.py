from pydantic import BaseModel, ConfigDict
from typing import Optional, List
from datetime import time, datetime


# --- Базовые схемы ---
class GroupSchema(BaseModel):
    id: Optional[int] = None
    name: str
    course: int
    model_config = ConfigDict(from_attributes=True)

class TeacherSchema(BaseModel):
    id: Optional[int] = None
    full_name: str
    department: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)

class SubjectSchema(BaseModel):
    id: Optional[int] = None
    name: str
    model_config = ConfigDict(from_attributes=True)

# --- Расписание ---
class TimetableSchema(BaseModel):
    id: Optional[int] = None
    group_id: int
    teacher_id: int
    subject_id: int
    classroom: str
    day_of_week: int
    week_number: int
    lesson_number: int
    start_time: time
    end_time: time
    model_config = ConfigDict(from_attributes=True)

# --- Новости ---
class NewsSchema(BaseModel):
    id: Optional[int] = None
    title: str
    content: str
    image_url: Optional[str] = None
    published_at: Optional[datetime] = None
    is_published: Optional[int] = 1
    model_config = ConfigDict(from_attributes=True)

class NewsUpdateSchema(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    image_url: Optional[str] = None
    is_published: Optional[int] = None

# --- Страницы ---
class PageSchema(BaseModel):
    id: Optional[int] = None
    slug: str
    title: str
    content: str
    updated_at: Optional[datetime] = None
    model_config = ConfigDict(from_attributes=True)

# --- Аутентификация ---
class Token(BaseModel):
    access_token: str
    token_type: str

class AdminSchema(BaseModel):
    id: int
    username: str
    role: str
    model_config = ConfigDict(from_attributes=True)

# --- Документы (для MinIO) ---
class DocumentSchema(BaseModel):
    id: Optional[int] = None
    filename: str
    object_name: str
    content_type: str
    size: int = 0
    category: str = "general"
    is_verified: int = 0
    pages: Optional[int] = None
    pdf_author: Optional[str] = None
    uploaded_by: Optional[str] = None
    uploaded_at: Optional[datetime] = None
    model_config = ConfigDict(from_attributes=True)


class DocumentUpdateSchema(BaseModel):
    category: Optional[str] = None
    is_verified: Optional[int] = None