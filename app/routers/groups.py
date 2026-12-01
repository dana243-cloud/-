from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import GroupDB, AdminDB
from app.schemas import GroupSchema
from app.auth import get_current_admin

router = APIRouter(prefix="/api/v1/groups", tags=["groups"])


@router.get("/", response_model=List[GroupSchema])
def get_groups(db: Session = Depends(get_db)):
    return db.query(GroupDB).all()


@router.post("/", response_model=GroupSchema)
def create_group(
    group: GroupSchema,
    db: Session = Depends(get_db),
    admin: AdminDB = Depends(get_current_admin),
):
    db_group = GroupDB(**group.model_dump(exclude={"id"}))
    db.add(db_group)
    db.commit()
    db.refresh(db_group)
    return db_group


@router.delete("/{group_id}")
def delete_group(
    group_id: int,
    db: Session = Depends(get_db),
    admin: AdminDB = Depends(get_current_admin),
):
    g = db.query(GroupDB).filter(GroupDB.id == group_id).first()
    if not g:
        raise HTTPException(status_code=404, detail="Группа не найдена")
    db.delete(g)
    db.commit()
    return {"message": f"Группа {group_id} удалена"}