from sqlalchemy.orm import Session
from app.models import PageDB
from app.schemas import PageSchema
from fastapi import HTTPException


class PageService:
    """Сервис для работы со статическими страницами."""

    @staticmethod
    def get_all(db: Session):
        return db.query(PageDB).all()

    @staticmethod
    def get_by_slug(db: Session, slug: str):
        page = db.query(PageDB).filter(PageDB.slug == slug).first()
        if not page:
            raise HTTPException(status_code=404, detail="Страница не найдена")
        return page

    @staticmethod
    def create(db: Session, data: PageSchema):
        if db.query(PageDB).filter(PageDB.slug == data.slug).first():
            raise HTTPException(status_code=400, detail="Страница с таким slug уже существует")
        db_page = PageDB(**data.model_dump(exclude={"id", "updated_at"}))
        db.add(db_page)
        db.commit()
        db.refresh(db_page)
        return db_page

    @staticmethod
    def update(db: Session, slug: str, data: PageSchema):
        existing = PageService.get_by_slug(db, slug)
        existing.title = data.title
        existing.content = data.content
        db.commit()
        db.refresh(existing)
        return existing

    @staticmethod
    def delete(db: Session, slug: str):
        page = PageService.get_by_slug(db, slug)
        db.delete(page)
        db.commit()
        return {"message": f"Страница '{slug}' удалена"}