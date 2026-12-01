from sqlalchemy.orm import Session
from app.models import NewsDB
from app.schemas import NewsSchema, NewsUpdateSchema
from fastapi import HTTPException

class NewsService:
    @staticmethod
    def get_published_news(db: Session):
        return db.query(NewsDB).filter(NewsDB.is_published == 1).order_by(NewsDB.published_at.desc()).all()

    @staticmethod
    def get_all_news(db: Session):
        return db.query(NewsDB).order_by(NewsDB.published_at.desc()).all()

    @staticmethod
    def get_news_by_id(db: Session, news_id: int):
        news = db.query(NewsDB).filter(NewsDB.id == news_id).first()
        if not news:
            raise HTTPException(status_code=404, detail="Новость не найдена")
        return news

    @staticmethod
    def create_news(db: Session, news_data: NewsSchema):
        db_news = NewsDB(**news_data.model_dump(exclude={"id", "published_at"}))
        db.add(db_news)
        db.commit()
        db.refresh(db_news)
        return db_news

    @staticmethod
    def update_news(db: Session, news_id: int, updates: NewsUpdateSchema):
        news = NewsService.get_news_by_id(db, news_id)
        for field, value in updates.model_dump(exclude_unset=True).items():
            setattr(news, field, value)
        db.commit()
        db.refresh(news)
        return news

    @staticmethod
    def delete_news(db: Session, news_id: int):
        news = NewsService.get_news_by_id(db, news_id)
        db.delete(news)
        db.commit()
        return {"message": f"Новость {news_id} удалена"}