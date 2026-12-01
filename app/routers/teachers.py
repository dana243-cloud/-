from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import TeacherDB, AdminDB
from app.schemas import TeacherSchema
from app.auth import get_current_admin

router = APIRouter(prefix="/api/v1/teachers", tags=["teachers"])


@router.get("/", response_model=List[TeacherSchema])
def get_teachers(db: Session = Depends(get_db)):
    return db.query(TeacherDB).all()


@router.post("/", response_model=TeacherSchema)
def create_teacher(
    teacher: TeacherSchema,
    db: Session = Depends(get_db),
    admin: AdminDB = Depends(get_current_admin),
):
    db_teacher = TeacherDB(**teacher.model_dump(exclude={"id"}))
    db.add(db_teacher)
    db.commit()
    db.refresh(db_teacher)
    return db_teacher


@router.delete("/{teacher_id}")
def delete_teacher(
    teacher_id: int,
    db: Session = Depends(get_db),
    admin: AdminDB = Depends(get_current_admin),
):
    t = db.query(TeacherDB).filter(TeacherDB.id == teacher_id).first()
    if not t:
        raise HTTPException(status_code=404, detail="Преподаватель не найден")
    db.delete(t)
    db.commit()
    return {"message": f"Преподаватель {teacher_id} удалён"}    