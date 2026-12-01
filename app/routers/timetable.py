from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
import pandas as pd
import io
import traceback
from datetime import time, datetime  # <-- ДОБАВЛЕН ИМПОРТ

from app.database import get_db
from app.models import TimetableDB, GroupDB, TeacherDB, SubjectDB, AdminDB
from app.schemas import TimetableSchema
from app.auth import get_current_admin

router = APIRouter(prefix="/api/v1/timetable", tags=["timetable"])


# ═══════════════════════════════════════════
# ВСПОМОГАТЕЛЬНАЯ ФУНКЦИЯ ДЛЯ ПАРСИНГА ВРЕМЕНИ
# ═══════════════════════════════════════════
def parse_time(value):
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    if isinstance(value, time):
        return value
    if isinstance(value, datetime):
        return value.time()
    if isinstance(value, str):
        value = value.strip()
        if not value:
            return None
        # Пробуем разные форматы
        for fmt in ('%H:%M', '%H:%M:%S', '%H.%M'):
            try:
                return datetime.strptime(value, fmt).time()
            except ValueError:
                continue
        # Если ничего не подошло, возвращаем None (или можно выбросить ошибку)
        return None
    # Если Excel вернул время как число (доля дня)
    if isinstance(value, (int, float)):
        # Преобразуем число в время (например, 0.333 = 08:00)
        total_seconds = int(value * 24 * 3600)
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        return time(hours, minutes)
    return None


@router.get("/", response_model=List[TimetableSchema])
def get_all(db: Session = Depends(get_db)):
    return db.query(TimetableDB).all()


@router.get("/group/{group_id}", response_model=List[TimetableSchema])
def get_by_group(group_id: int, db: Session = Depends(get_db)):
    return db.query(TimetableDB).filter(TimetableDB.group_id == group_id).all()


@router.get("/teacher/{teacher_id}", response_model=List[TimetableSchema])
def get_by_teacher(teacher_id: int, db: Session = Depends(get_db)):
    return db.query(TimetableDB).filter(TimetableDB.teacher_id == teacher_id).all()


@router.post("/upload-excel")
async def upload_timetable_excel(
        file: UploadFile = File(...),
        db: Session = Depends(get_db),
        admin: AdminDB = Depends(get_current_admin),
):
    if not file.filename.endswith('.xlsx'):
        raise HTTPException(status_code=400, detail="Загрузите файл в формате .xlsx")

    try:
        contents = await file.read()
        xls = pd.ExcelFile(io.BytesIO(contents))

        # Очищаем старое расписание
        db.query(TimetableDB).delete()
        db.commit()

        added_count = 0

        for sheet_name in xls.sheet_names:
            df = pd.read_excel(xls, sheet_name=sheet_name, header=None)

            # Ищем строку с заголовками (где есть слово "День" и "Группа")
            header_idx = -1
            for i, row in df.iterrows():
                row_values = [str(val).strip() for val in row.values if pd.notna(val)]
                if "День" in row_values and "Группа" in row_values:
                    header_idx = i
                    break

            if header_idx == -1:
                continue

            for idx in range(header_idx + 1, len(df)):
                row = df.iloc[idx]

                if pd.isna(row.iloc[0]) or pd.isna(row.iloc[4]):
                    continue

                try:
                    day = int(row.iloc[0])
                    lesson_num = int(row.iloc[1])

                    # ═══ ИСПОЛЬЗУЕМ ПАРСЕР ВРЕМЕНИ ═══
                    start_time = parse_time(row.iloc[2])
                    end_time = parse_time(row.iloc[3])

                    # Если время не распозналось, пропускаем строку
                    if start_time is None or end_time is None:
                        continue

                    group_raw = str(row.iloc[4]).strip()
                    subject_name = str(row.iloc[5]).strip()
                    teacher_name = str(row.iloc[6]).strip()
                    room = str(row.iloc[7]).strip() if pd.notna(row.iloc[7]) else "—"

                    groups_list = group_raw.split(',')

                    for g_name in groups_list:
                        g_name = g_name.replace('*', '').strip()
                        if not g_name: continue

                        group = db.query(GroupDB).filter(GroupDB.name == g_name).first()
                        if not group:
                            group = GroupDB(name=g_name, course=1)
                            db.add(group)
                            db.commit()

                        teacher = db.query(TeacherDB).filter(TeacherDB.full_name == teacher_name).first()
                        if not teacher:
                            teacher = TeacherDB(full_name=teacher_name)
                            db.add(teacher)
                            db.commit()

                        subject = db.query(SubjectDB).filter(SubjectDB.name == subject_name).first()
                        if not subject:
                            subject = SubjectDB(name=subject_name)
                            db.add(subject)
                            db.commit()

                        new_entry = TimetableDB(
                            group_id=group.id,
                            teacher_id=teacher.id,
                            subject_id=subject.id,
                            classroom=room,
                            day_of_week=day,
                            week_number=1,
                            lesson_number=lesson_num,
                            start_time=start_time,  # <-- ТЕПЕРЬ ОБЪЕКТ time
                            end_time=end_time  # <-- ТЕПЕРЬ ОБЪЕКТ time
                        )
                        db.add(new_entry)
                        added_count += 1

                except Exception as row_error:
                    print(f"Ошибка в строке {idx} на листе '{sheet_name}': {row_error}")
                    continue

        db.commit()
        return {"message": f"Успешно загружено пар: {added_count}"}

    except Exception as e:
        db.rollback()
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Ошибка: {str(e)}")