"""
CRUD операции для работы с проектами
"""

from sqlalchemy.orm import Session

from src.api.models.models import Project
from src.api.models.schemas import ProjectCreate, ProjectUpdate


class ProjectCRUD:
    """CRUD операции для модели Project"""

    @staticmethod
    def create(db: Session, project: ProjectCreate) -> Project:
        """Создать новый проект"""
        db_project = Project(**project.dict())
        db.add(db_project)
        db.commit()
        db.refresh(db_project)
        return db_project

    @staticmethod
    def get_by_id(db: Session, project_id: int) -> Project | None:
        """Получить проект по ID"""
        return db.query(Project).filter(Project.id == project_id).first()

    @staticmethod
    def get_by_name(db: Session, name: str) -> Project | None:
        """Получить проект по name (geo7a, math6v и т.д.)"""
        return db.query(Project).filter(Project.name == name).first()

    @staticmethod
    def get_all(db: Session, skip: int = 0, limit: int = 100) -> list[Project]:
        """Получить все проекты"""
        return db.query(Project).offset(skip).limit(limit).all()

    @staticmethod
    def update(
        db: Session, project_id: int, project_update: ProjectUpdate
    ) -> Project | None:
        """Обновить проект"""
        db_project = db.query(Project).filter(Project.id == project_id).first()
        if not db_project:
            return None

        update_data = project_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_project, field, value)

        db.commit()
        db.refresh(db_project)
        return db_project

    @staticmethod
    def delete(db: Session, project_id: int) -> bool:
        """Удалить проект"""
        db_project = db.query(Project).filter(Project.id == project_id).first()
        if not db_project:
            return False

        db.delete(db_project)
        db.commit()
        return True

    @staticmethod
    def update_progress(
        db: Session,
        project_id: int,
        completed: int = 0,
        failed: int = 0,
        status: str | None = None,
    ) -> Project | None:
        """Обновить прогресс проекта"""
        db_project = db.query(Project).filter(Project.id == project_id).first()
        if not db_project:
            return None

        if completed > 0:
            db_project.completed_batches += completed
        if failed > 0:
            db_project.failed_batches += failed
        if status:
            db_project.status = status

        db.commit()
        db.refresh(db_project)
        return db_project
