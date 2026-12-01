from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import AdminDB
from app.schemas import NewsSchema, NewsUpdateSchema
from app.auth import get_current_admin
from app.services.news_service import NewsService

router = APIRouter(prefix="/api/v1/news", tags=["news"])


@router.get("/", response_model=List[NewsSchema])
def get_news(db: Session = Depends(get_db)):
    return NewsService.get_published(db)


@router.get("/all", response_model=List[NewsSchema])
def get_all_news(db: Session = Depends(get_db), admin: AdminDB = Depends(get_current_admin)):
    return NewsService.get_all(db)


@router.get("/{news_id}", response_model=NewsSchema)
def get_news_by_id(news_id: int, db: Session = Depends(get_db)):
    return NewsService.get_by_id(db, news_id)


@router.post("/", response_model=NewsSchema)
def create_news(news: NewsSchema, db: Session = Depends(get_db), admin: AdminDB = Depends(get_current_admin)):
    return NewsService.create(db, news)


@router.put("/{news_id}", response_model=NewsSchema)
def update_news(news_id: int, updates: NewsUpdateSchema, db: Session = Depends(get_db), admin: AdminDB = Depends(get_current_admin)):
    return NewsService.update(db, news_id, updates)


@router.delete("/{news_id}")
def delete_news(news_id: int, db: Session = Depends(get_db), admin: AdminDB = Depends(get_current_admin)):
    return NewsService.delete(db, news_id)