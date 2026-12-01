from sqlalchemy.orm import Session
from app.models import TimetableDB, GroupDB, TeacherDB, SubjectDB
from app.schemas import TimetableSchema
from fastapi import HTTPException


class TimetableService:
    """Сервис для работы с расписанием."""

    @staticmethod
    def get_all(db: Session):
        return db.query(TimetableDB).all()

    @staticmethod
    def get_by_group(db: Session, group_id: int):
        return db.query(TimetableDB).filter(TimetableDB.group_id == group_id).all()

    @staticmethod
    def get_by_teacher(db: Session, teacher_id: int):
        return db.query(TimetableDB).filter(TimetableDB.teacher_id == teacher_id).all()

    @staticmethod
    def _validate_relations(db: Session, data: TimetableSchema):
        """Проверяем, что группа/преподаватель/предмет существуют."""
        if not db.query(GroupDB).filter(GroupDB.id == data.group_id).first():
            raise HTTPException(status_code=404, detail="Группа не найдена")
        if not db.query(TeacherDB).filter(TeacherDB.id == data.teacher_id).first():
            raise HTTPException(status_code=404, detail="Преподаватель не найден")
        if not db.query(SubjectDB).filter(SubjectDB.id == data.subject_id).first():
            raise HTTPException(status_code=404, detail="Предмет не найден")

    @staticmethod
    def add_entry(db: Session, data: TimetableSchema):
        TimetableService._validate_relations(db, data)
        db_entry = TimetableDB(**data.model_dump(exclude={"id"}))
        db.add(db_entry)
        db.commit()
        db.refresh(db_entry)
        return db_entry

    @staticmethod
    def delete_entry(db: Session, entry_id: int):
        entry = db.query(TimetableDB).filter(TimetableDB.id == entry_id).first()
        if not entry:
            raise HTTPException(status_code=404, detail="Запись не найдена")
        db.delete(entry)
        db.commit()
        return {"message": f"Запись {entry_id} удалена"}