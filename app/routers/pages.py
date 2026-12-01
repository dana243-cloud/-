from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import AdminDB
from app.schemas import PageSchema
from app.auth import get_current_admin
from app.services.page_service import PageService

router = APIRouter(prefix="/api/v1/pages", tags=["pages"])


@router.get("/", response_model=List[PageSchema])
def get_pages(db: Session = Depends(get_db)):
    return PageService.get_all(db)


@router.get("/{slug}", response_model=PageSchema)
def get_page(slug: str, db: Session = Depends(get_db)):
    return PageService.get_by_slug(db, slug)


@router.post("/", response_model=PageSchema)
def create_page(page: PageSchema, db: Session = Depends(get_db), admin: AdminDB = Depends(get_current_admin)):
    return PageService.create(db, page)


@router.put("/{slug}", response_model=PageSchema)
def update_page(slug: str, page: PageSchema, db: Session = Depends(get_db), admin: AdminDB = Depends(get_current_admin)):
    return PageService.update(db, slug, page)


@router.delete("/{slug}")
def delete_page(slug: str, db: Session = Depends(get_db), admin: AdminDB = Depends(get_current_admin)):
    return PageService.delete(db, slug)