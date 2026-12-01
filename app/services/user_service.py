from sqlalchemy.orm import Session
from app.models import AdminDB
from app.schemas import Token
from app.auth import verify_password, create_access_token, hash_password
from fastapi import HTTPException


class UserService:
    """Сервис для работы с пользователями (Admin)."""

    @staticmethod
    def login(db: Session, username: str, password: str) -> Token:
        admin = db.query(AdminDB).filter(AdminDB.username == username).first()
        if not admin or not verify_password(password, admin.hashed_password):
            raise HTTPException(status_code=401, detail="Неверный логин или пароль")
        token = create_access_token({"sub": admin.username, "role": admin.role})
        return Token(access_token=token, token_type="bearer")

    @staticmethod
    def create_default_admin(db: Session):
        if not db.query(AdminDB).filter(AdminDB.username == "admin").first():
            admin = AdminDB(
                username="admin",
                hashed_password=hash_password("admin123"),
                role="admin",
            )
            db.add(admin)
            db.commit()
            print("Создан админ: admin / admin123")