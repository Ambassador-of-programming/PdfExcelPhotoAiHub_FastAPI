"""
API endpoints для работы с проектами решебников
"""

from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from src.api.crud.batch_crud import ProjectBatchCRUD
from src.api.crud.project_crud import ProjectCRUD
from src.api.crud.task_crud import ProjectTaskCRUD
from src.api.crud.theory_crud import ProjectTheoryCRUD
from src.api.models.schemas import (
    ProjectBatchResponse,
    ProjectCreate,
    ProjectResponse,
    ProjectTaskResponse,
    ProjectTheoryResponse,
    ProjectUpdate,
)
from src.api.utils.excel_loader import ExcelLoader
from src.api.utils.project_setup import project_setup
from src.database import get_db

projects_api = APIRouter(tags=["Projects"])


@projects_api.post(
    "/projects", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED
)
def create_project(project: ProjectCreate, db: Session = Depends(get_db)):
    """Создать новый проект"""
    # Проверяем, что проект с таким именем не существует
    existing = ProjectCRUD.get_by_name(db, project.name)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Проект с именем '{project.name}' уже существует",
        )

    # Проверяем, что файлы существуют
    if not Path(project.excel_path).exists():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Excel файл не найден: {project.excel_path}",
        )

    if not Path(project.textbook_dir).exists():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Папка textbook не найдена: {project.textbook_dir}",
        )

    # Создаём проект
    db_project = ProjectCRUD.create(db, project)
    return db_project


@projects_api.get("/projects", response_model=list[ProjectResponse])
def get_projects(
    skip: int = 0,
    limit: int = 100,
    status_filter: str | None = None,
    db: Session = Depends(get_db),
):
    """Получить список всех проектов"""
    projects = ProjectCRUD.get_all(db, skip=skip, limit=limit)

    if status_filter:
        projects = [p for p in projects if p.status == status_filter]

    return projects


@projects_api.get("/projects/{project_id}", response_model=ProjectResponse)
def get_project(project_id: int, db: Session = Depends(get_db)):
    """Получить информацию о проекте"""
    project = ProjectCRUD.get_by_id(db, project_id)
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Проект с ID {project_id} не найден",
        )
    return project


@projects_api.put("/projects/{project_id}", response_model=ProjectResponse)
def update_project(
    project_id: int, project_update: ProjectUpdate, db: Session = Depends(get_db)
):
    """Обновить информацию о проекте"""
    project = ProjectCRUD.update(db, project_id, project_update)
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Проект с ID {project_id} не найден",
        )
    return project


@projects_api.delete("/projects/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(project_id: int, db: Session = Depends(get_db)):
    """Удалить проект"""
    success = ProjectCRUD.delete(db, project_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Проект с ID {project_id} не найден",
        )
    return None


@projects_api.post("/projects/{project_id}/validate")
def validate_project(project_id: int, db: Session = Depends(get_db)):
    """Валидировать Excel файл проекта"""
    project = ProjectCRUD.get_by_id(db, project_id)
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Проект с ID {project_id} не найден",
        )

    # Валидируем Excel
    loader = ExcelLoader(project.excel_path)
    if not loader.load():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ошибка при загрузке Excel файла",
        )

    success, errors = loader.validate()
    stats = loader.get_statistics()

    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Ошибки валидации: {errors}",
        )

    return {
        "status": "valid",
        "message": "Excel файл успешно валидирован",
        "statistics": stats,
    }


@projects_api.get(
    "/projects/{project_id}/batches", response_model=list[ProjectBatchResponse]
)
def get_project_batches(
    project_id: int, skip: int = 0, limit: int = 100, db: Session = Depends(get_db)
):
    """Получить список batch'ей проекта"""
    # Проверяем, что проект существует
    project = ProjectCRUD.get_by_id(db, project_id)
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Проект с ID {project_id} не найден",
        )

    batches = ProjectBatchCRUD.get_by_project(db, project_id, skip=skip, limit=limit)
    return batches


@projects_api.get("/projects/{project_id}/batches/{batch_id}/progress")
def get_batch_progress(project_id: int, batch_id: str, db: Session = Depends(get_db)):
    """Получить прогресс обработки batch'а"""
    # Проверяем, что проект существует
    project = ProjectCRUD.get_by_id(db, project_id)
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Проект с ID {project_id} не найден",
        )

    # Получаем batch
    batch = ProjectBatchCRUD.get_by_project_and_batch_id(db, project_id, batch_id)
    if not batch:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Batch '{batch_id}' не найден",
        )

    # Получаем статистику задач
    stats = ProjectTaskCRUD.get_batch_statistics(db, project_id, batch_id)

    return {
        "batch_id": batch_id,
        "batch_title": batch.title,
        "batch_status": batch.status,
        "task_statistics": stats,
    }


@projects_api.get(
    "/projects/{project_id}/tasks", response_model=list[ProjectTaskResponse]
)
def get_project_tasks(
    project_id: int,
    skip: int = 0,
    limit: int = 100,
    status_filter: str | None = None,
    db: Session = Depends(get_db),
):
    """Получить список задач проекта"""
    # Проверяем, что проект существует
    project = ProjectCRUD.get_by_id(db, project_id)
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Проект с ID {project_id} не найден",
        )

    tasks = ProjectTaskCRUD.get_by_project(db, project_id, skip=skip, limit=limit)

    if status_filter:
        tasks = [t for t in tasks if t.status == status_filter]

    return tasks


@projects_api.get(
    "/projects/{project_id}/tasks/{task_id}", response_model=ProjectTaskResponse
)
def get_project_task(project_id: int, task_id: str, db: Session = Depends(get_db)):
    """Получить задачу по ID"""
    # Проверяем, что проект существует
    project = ProjectCRUD.get_by_id(db, project_id)
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Проект с ID {project_id} не найден",
        )

    task = ProjectTaskCRUD.get_by_task_id(db, project_id, task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Задача '{task_id}' не найдена",
        )

    return task


@projects_api.get(
    "/projects/{project_id}/theories", response_model=list[ProjectTheoryResponse]
)
def get_project_theories(
    project_id: int, skip: int = 0, limit: int = 100, db: Session = Depends(get_db)
):
    """Получить список теории проекта"""
    # Проверяем, что проект существует
    project = ProjectCRUD.get_by_id(db, project_id)
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Проект с ID {project_id} не найден",
        )

    theories = ProjectTheoryCRUD.get_by_project(db, project_id, skip=skip, limit=limit)
    return theories


@projects_api.get("/projects/{project_id}/progress")
def get_project_progress(project_id: int, db: Session = Depends(get_db)):
    """Получить общий прогресс проекта"""
    project = ProjectCRUD.get_by_id(db, project_id)
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Проект с ID {project_id} не найден",
        )

    batch_progress = ProjectBatchCRUD.get_progress(db, project_id)

    return {
        "project_id": project_id,
        "project_name": project.name,
        "project_status": project.status,
        "total_batches": project.total_batches,
        "completed_batches": project.completed_batches,
        "failed_batches": project.failed_batches,
        "total_tasks": project.total_tasks,
        "batch_progress": batch_progress,
    }


# ============================================================================
# 🆕 ENDPOINTS ДЛЯ ИНИЦИАЛИЗАЦИИ И УПРАВЛЕНИЯ СТРУКТУРОЙ ПРОЕКТА
# ============================================================================


@projects_api.post("/setup/{project_name}")
def setup_project_structure(project_name: str):
    """
    🆕 Создать структуру папок для проекта

    Args:
        project_name: Название проекта на латинице (например: geo7a, math6v)

    Returns:
        Dict с путями ко всем созданным папкам

    Example:
        POST /setup/geo7a
        Response:
        {
            "project_dir": "/data/projects/geo7a",
            "textbook_dir": "/data/projects/geo7a/textbook",
            "competitor_dir": "/data/projects/geo7a/competitor",
            "output_dir": "/data/projects/geo7a/output",
            "excel_dir": "/data/projects/geo7a/excel",
            "logs_dir": "/data/projects/geo7a/logs"
        }
    """
    try:
        paths = project_setup.create_project_structure(project_name)
        return {
            "status": "success",
            "message": f"Структура проекта '{project_name}' успешно создана",
            "paths": paths,
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Ошибка при создании структуры: {str(e)}",
        )


@projects_api.post("/upload-excel/{project_name}")
async def upload_excel_file(project_name: str, file: UploadFile = File(...)):
    """
    🆕 Загрузить Excel файл в проект

    Args:
        project_name: Название проекта
        file: Excel файл (.xlsx)

    Returns:
        Dict с информацией о загруженном файле и ссылкой на него

    Example:
        POST /upload-excel/geo7a
        Content-Type: multipart/form-data

        Response:
        {
            "status": "success",
            "filename": "master.xlsx",
            "file_path": "/data/projects/geo7a/excel/master.xlsx",
            "size": 1024000,
            "download_url": "/downloads/excel/geo7a/master.xlsx"
        }
    """
    try:
        # Проверяем расширение файла
        if not file.filename.endswith((".xlsx", ".xls")):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Файл должен быть в формате Excel (.xlsx или .xls)",
            )

        # Читаем содержимое файла
        content = await file.read()

        # Сохраняем файл
        file_path = project_setup.save_excel_file(project_name, content, file.filename)

        return {
            "status": "success",
            "message": f"Файл '{file.filename}' успешно загружен",
            "filename": file.filename,
            "file_path": file_path,
            "size": len(content),
            "download_url": f"/downloads/excel/{project_name}/{file.filename}",
        }
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка при загрузке файла: {str(e)}",
        )


@projects_api.get("/excel-files/{project_name}")
def get_excel_files(project_name: str):
    """
    🆕 Получить список всех Excel файлов проекта

    Args:
        project_name: Название проекта

    Returns:
        List[Dict] со списком файлов и их информацией

    Example:
        GET /excel-files/geo7a

        Response:
        {
            "project_name": "geo7a",
            "excel_dir": "/data/projects/geo7a/excel",
            "total_files": 2,
            "files": [
                {
                    "filename": "master.xlsx",
                    "path": "/data/projects/geo7a/excel/master.xlsx",
                    "size": 1024000,
                    "created_at": "2024-12-20T10:30:45",
                    "modified_at": "2024-12-20T10:30:45"
                },
                {
                    "filename": "backup.xlsx",
                    "path": "/data/projects/geo7a/excel/backup.xlsx",
                    "size": 512000,
                    "created_at": "2024-12-19T15:20:30",
                    "modified_at": "2024-12-19T15:20:30"
                }
            ]
        }
    """
    try:
        files = project_setup.get_excel_files(project_name)

        return {
            "project_name": project_name,
            "excel_dir": f"/data/projects/{project_name}/excel",
            "total_files": len(files),
            "files": files,
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка при получении списка файлов: {str(e)}",
        )


@projects_api.delete("/excel-files/{project_name}/{filename}")
def delete_excel_file(project_name: str, filename: str):
    """
    🆕 Удалить Excel файл из проекта

    Args:
        project_name: Название проекта
        filename: Название файла (например: master.xlsx)

    Returns:
        Dict со статусом удаления

    Example:
        DELETE /excel-files/geo7a/master.xlsx

        Response:
        {
            "status": "success",
            "message": "Файл 'master.xlsx' успешно удален",
            "filename": "master.xlsx",
            "project_name": "geo7a"
        }
    """
    try:
        deleted = project_setup.delete_excel_file(project_name, filename)

        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Файл '{filename}' не найден в проекте '{project_name}'",
            )

        return {
            "status": "success",
            "message": f"Файл '{filename}' успешно удален",
            "filename": filename,
            "project_name": project_name,
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка при удалении файла: {str(e)}",
        )


@projects_api.get("/project-structure/{project_name}")
def get_project_structure(project_name: str):
    """
    🆕 Получить информацию о структуре проекта

    Args:
        project_name: Название проекта

    Returns:
        Dict с информацией о папках и их содержимом

    Example:
        GET /project-structure/geo7a

        Response:
        {
            "project_name": "geo7a",
            "project_exists": true,
            "total_size_mb": 125.5,
            "folders": {
                "project_dir": {
                    "path": "/data/projects/geo7a",
                    "files": 0,
                    "directories": 6,
                    "exists": true
                },
                "textbook_dir": {
                    "path": "/data/projects/geo7a/textbook",
                    "files": 50,
                    "directories": 0,
                    "exists": true
                },
                ...
            }
        }
    """
    try:
        paths = project_setup.get_project_paths(project_name)

        if not paths:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Проект '{project_name}' не инициализирован",
            )

        stats = project_setup.get_directory_stats(project_name)
        total_size = project_setup.get_project_size(project_name)

        return {
            "project_name": project_name,
            "project_exists": True,
            "total_size_bytes": total_size,
            "total_size_mb": round(total_size / (1024 * 1024), 2),
            "folders": stats,
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка при получении информации о структуре: {str(e)}",
        )
