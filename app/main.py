from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from pathlib import Path

from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from app.database import Base, engine, SessionLocal
from app.services.user_service import UserService
from app.routers import auth, groups, teachers, subjects, timetable, news, pages, documents

# ═══ 1. Создаём таблицы ═══
Base.metadata.create_all(bind=engine)

# ═══ 2. Создаём админа ═══
_db = SessionLocal()
try:
    UserService.create_default_admin(_db)
finally:
    _db.close()

# ═══ 3. Создаём limiter (ДО app!) ═══
limiter = Limiter(key_func=get_remote_address)

# ═══ 4. Создаём app ═══
app = FastAPI(title="УКБУиТК API", version="1.0.0")

# ═══ 5. Подключаем limiter к app (ПОСЛЕ app!) ═══
app.state.limiter = limiter
app.add_middleware(SlowAPIMiddleware)

# ═══ 6. Обработчик превышения лимита ═══
@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request: Request, exc: RateLimitExceeded):
    return JSONResponse(
        status_code=429,
        content={"detail": "Слишком много попыток. Попробуйте позже."}
    )

# ═══ 7. API-роутеры ═══
app.include_router(auth.router)
app.include_router(groups.router)
app.include_router(teachers.router)
app.include_router(subjects.router)
app.include_router(timetable.router)  # ← Роутер расписания (в нем наша загрузка)
app.include_router(news.router)
app.include_router(pages.router)
app.include_router(documents.router)

# ═══ 8. Фронтенд (в самом конце!) ═══
ROOT_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = ROOT_DIR / "frontend"

print(f"📁 Frontend dir: {FRONTEND_DIR} (exists: {FRONTEND_DIR.exists()})")

if FRONTEND_DIR.exists():
    print("📄 Files in frontend:", [f.name for f in FRONTEND_DIR.iterdir()])
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")