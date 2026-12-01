import io
from typing import List, Optional

from fastapi import APIRouter, Depends, UploadFile, File, Form, Query, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
import urllib.parse

from app.database import get_db
from app.models import AdminDB
from app.schemas import DocumentSchema, DocumentUpdateSchema
from app.auth import get_current_admin
from app.services.document_service import DocumentService

router = APIRouter(prefix="/api/v1/documents", tags=["documents"])


# ═══════════════════════════════════════════════════════════
#  ВАЖНО: специфичные пути (/upload, /archive/...) идут ВЫШЕ
#  динамических (/{doc_id}), иначе FastAPI перепутает.
# ═══════════════════════════════════════════════════════════


@router.get("/", response_model=List[DocumentSchema])
def list_documents(
    category: Optional[str] = Query(None, description="Фильтр по категории"),
    db: Session = Depends(get_db),
):
    """Публичный список документов."""
    return DocumentService.get_all(db, category)


@router.post("/upload", response_model=DocumentSchema)
async def upload_document(
    file: UploadFile = File(...),
    category: str = Form("general"),
    db: Session = Depends(get_db),
    admin: AdminDB = Depends(get_current_admin),
):
    """Загрузка документа. Требует авторизации."""
    return await DocumentService.upload_document(db, file, category, admin.username)


@router.get("/archive/download")
def download_archive(
    category: Optional[str] = Query(None, description="Категория документов (например, 'приказ')"),
    doc_ids: Optional[str] = Query(None, description="ID документов через запятую: 1,2,3"),
    db: Session = Depends(get_db),
):
    """
    Скачать ZIP-архив с документами.

    - Без параметров — все документы.
    - С `category` — только указанной категории.
    - С `doc_ids` — только конкретные.
    """
    parsed_ids = None
    if doc_ids:
        try:
            parsed_ids = [int(x.strip()) for x in doc_ids.split(",") if x.strip()]
        except ValueError:
            raise HTTPException(status_code=400, detail="doc_ids должны быть числами через запятую")

    zip_bytes, archive_name = DocumentService.download_archive(
        db, category=category, doc_ids=parsed_ids
    )

    # Правильное кодирование имени файла (RFC 5987) — поддержка кириллицы
    encoded_name = urllib.parse.quote(archive_name)

    # Обычное имя для старых браузеров (без кириллицы)
    ascii_name = archive_name.encode("ascii", "ignore").decode("ascii") or "archive.zip"

    return StreamingResponse(
        io.BytesIO(zip_bytes),
        media_type="application/zip",
        headers={
            # Двойной формат: старые браузеры берут filename, новые — filename* с UTF-8
            "Content-Disposition": (
                f'attachment; filename="{ascii_name}"; '
                f"filename*=UTF-8''{encoded_name}"
            ),
            "Content-Length": str(len(zip_bytes)),
            "Cache-Control": "no-cache",
        },
    )

# ───────────────────────────────────────────────────────────
#  Всё, что содержит {doc_id}, идёт ПОСЛЕ специфичных путей
# ───────────────────────────────────────────────────────────


@router.get("/{doc_id}", response_model=DocumentSchema)
def get_document(doc_id: int, db: Session = Depends(get_db)):
    return DocumentService.get_by_id(db, doc_id)


@router.get("/{doc_id}/download")
def download_document(doc_id: int, db: Session = Depends(get_db)):
    doc, file_obj = DocumentService.get_file_stream(doc_id, db)
    return StreamingResponse(
        file_obj,
        media_type=doc.content_type,
        headers={"Content-Disposition": f'attachment; filename="{doc.filename}"'},
    )


@router.post("/{doc_id}/verify", response_model=DocumentSchema)
def verify_document(
    doc_id: int,
    db: Session = Depends(get_db),
    admin: AdminDB = Depends(get_current_admin),
):
    """Пометить документ как проверенный."""
    return DocumentService.verify_document(db, doc_id)


@router.delete("/{doc_id}")
def delete_document(
    doc_id: int,
    db: Session = Depends(get_db),
    admin: AdminDB = Depends(get_current_admin),
):
    return DocumentService.delete_document(db, doc_id)