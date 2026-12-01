from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import SubjectDB, AdminDB
from app.schemas import SubjectSchema
from app.auth import get_current_admin

router = APIRouter(prefix="/api/v1/subjects", tags=["subjects"])


@router.get("/", response_model=List[SubjectSchema])
def get_subjects(db: Session = Depends(get_db)):
    return db.query(SubjectDB).all()


@router.post("/", response_model=SubjectSchema)
def create_subject(
    subject: SubjectSchema,
    db: Session = Depends(get_db),
    admin: AdminDB = Depends(get_current_admin),
):
    db_subject = SubjectDB(**subject.model_dump(exclude={"id"}))
    db.add(db_subject)
    db.commit()
    db.refresh(db_subject)
    return db_subject


@router.delete("/{subject_id}")
def delete_subject(
    subject_id: int,
    db: Session = Depends(get_db),
    admin: AdminDB = Depends(get_current_admin),
):
    s = db.query(SubjectDB).filter(SubjectDB.id == subject_id).first()
    if not s:
        raise HTTPException(status_code=404, detail="Предмет не найден")
    db.delete(s)
    db.commit()
    return {"message": f"Предмет {subject_id} удалён"}