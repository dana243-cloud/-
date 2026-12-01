from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, Request
from slowapi import Limiter
from slowapi.util import get_remote_address
from fastapi.security import OAuth2PasswordRequestForm

from app.database import get_db
from app.models import AdminDB
from app.schemas import Token, AdminSchema
from app.auth import get_current_admin
from app.services.user_service import UserService

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])
router = APIRouter(prefix="/api/v1/auth", tags=["auth"])
limiter = Limiter(key_func=get_remote_address)

@router.post("/login", response_model=Token)
@limiter.limit("5/minute")
def login(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    return UserService.login(db, form_data.username, form_data.password)


@router.get("/me", response_model=AdminSchema)
def get_me(current: AdminDB = Depends(get_current_admin)):
    return current