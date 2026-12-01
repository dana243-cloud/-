import os
import io
import uuid

from pathlib import Path
from typing import Optional, List, BinaryIO

from fastapi import HTTPException, UploadFile
from pypdf import PdfReader
from sqlalchemy.orm import Session

from app.models import DocumentDB


# Корневая папка для загруженных файлов
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


class DocumentService:
    """
    Сервис для работы с документами.
    Хранит файлы локально в папке uploads/ (вместо MinIO).
    """

    # --- Сохранение файла на диск ---
    @staticmethod
    def save_file(file_bytes: bytes, object_name: str) -> str:
        """Сохраняет байты в uploads/{object_name}. Возвращает путь."""
        full_path = UPLOAD_DIR / object_name
        full_path.parent.mkdir(parents=True, exist_ok=True)
        with open(full_path, "wb") as f:
            f.write(file_bytes)
        return str(full_path)

    # --- Метаданные PDF ---
    @staticmethod
    def parse_pdf_metadata(file_bytes: bytes) -> dict:
        """Парсит метаданные PDF. Возвращает {pages, author}."""
        try:
            reader = PdfReader(io.BytesIO(file_bytes))
            meta = reader.metadata or {}
            return {
                "pages": len(reader.pages),
                "author": str(meta.get("/Author", "")) or None,
            }
        except Exception as e:
            print(f"⚠️ Не удалось распарсить PDF: {e}")
            return {"pages": None, "author": None}

    # --- Загрузка документа (полный пайплайн) ---
    @staticmethod
    async def upload_document(
        db: Session,
        file: UploadFile,
        category: str,
        uploaded_by: str,
    ) -> DocumentDB:
        file_bytes = await file.read()
        if not file_bytes:
            raise HTTPException(status_code=400, detail="Пустой файл")

        # Генерируем уникальное имя
        ext = file.filename.split(".")[-1] if "." in file.filename else "bin"
        object_name = f"{category}/{uuid.uuid4().hex}.{ext}"

        # Сохраняем файл на диск
        DocumentService.save_file(file_bytes, object_name)

        # Парсим PDF, если это PDF
        pages, author = None, None
        if file.content_type == "application/pdf" or ext.lower() == "pdf":
            meta = DocumentService.parse_pdf_metadata(file_bytes)
            pages, author = meta["pages"], meta["author"]

        # Сохраняем метаданные в БД
        doc = DocumentDB(
            filename=file.filename,
            object_name=object_name,
            content_type=file.content_type or "application/octet-stream",
            size=len(file_bytes),
            category=category,
            pages=pages,
            pdf_author=author,
            uploaded_by=uploaded_by,
        )
        db.add(doc)
        db.commit()
        db.refresh(doc)
        return doc

    # --- Список документов ---
    @staticmethod
    def get_all(db: Session, category: Optional[str] = None) -> List[DocumentDB]:
        q = db.query(DocumentDB)
        if category:
            q = q.filter(DocumentDB.category == category)
        return q.order_by(DocumentDB.uploaded_at.desc()).all()

    @staticmethod
    def get_by_id(db: Session, doc_id: int) -> DocumentDB:
        doc = db.query(DocumentDB).filter(DocumentDB.id == doc_id).first()
        if not doc:
            raise HTTPException(status_code=404, detail="Документ не найден")
        return doc

    # --- Верификация ---
    @staticmethod
    def verify_document(db: Session, doc_id: int) -> DocumentDB:
        doc = DocumentService.get_by_id(db, doc_id)
        doc.is_verified = 1
        db.commit()
        db.refresh(doc)
        return doc

    # --- Удаление (файл + запись в БД) ---
    @staticmethod
    def delete_document(db: Session, doc_id: int) -> dict:
        doc = DocumentService.get_by_id(db, doc_id)
        full_path = UPLOAD_DIR / doc.object_name
        if full_path.exists():
            try:
                os.remove(full_path)
            except Exception as e:
                print(f"⚠️ Не удалось удалить файл: {e}")
        db.delete(doc)
        db.commit()
        return {"message": f"Документ {doc_id} удалён"}

    # --- Скачивание файла ---
    @staticmethod
    def get_file_stream(doc_id: int, db: Session) -> tuple[DocumentDB, BinaryIO]:
        doc = DocumentService.get_by_id(db, doc_id)
        full_path = UPLOAD_DIR / doc.object_name
        if not full_path.exists():
            raise HTTPException(status_code=404, detail="Файл не найден на диске")
        return doc, open(full_path, "rb")

    # --- Скачивание архива с документами ---
    @staticmethod
    def download_archive(
            db: Session,
            category: Optional[str] = None,
            doc_ids: Optional[List[int]] = None,
    ) -> tuple[bytes, str]:
        """
        Собирает ZIP-архив из документов.

        Приоритет:
        1. Если передан doc_ids — берём только их.
        2. Иначе — берём все документы (или по category, если указана).

        Возвращает (байты ZIP, имя файла).
        """
        import zipfile

        # Определяем, какие документы попали в архив
        query = db.query(DocumentDB)
        if doc_ids:
            query = query.filter(DocumentDB.id.in_(doc_ids))
        elif category:
            query = query.filter(DocumentDB.category == category)

        documents = query.all()
        if not documents:
            raise HTTPException(status_code=404, detail="Нет документов для архивации")

        # Собираем ZIP в памяти
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
            for doc in documents:
                file_path = UPLOAD_DIR / doc.object_name
                if not file_path.exists():
                    # Пропускаем отсутствующие файлы
                    print(f"⚠️ Файл не найден: {file_path}")
                    continue

                # Имя внутри архива: {id}_{оригинальное_имя}
                arcname = f"{doc.id}_{doc.filename}"
                zf.write(file_path, arcname=arcname)

        zip_buffer.seek(0)
        zip_bytes = zip_buffer.getvalue()

        # Имя архива
        if category:
            archive_name = f"{category}_archive.zip"
        elif doc_ids:
            archive_name = f"documents_{len(doc_ids)}_items.zip"
        else:
            archive_name = "all_documents.zip"

        return zip_bytes, archive_name