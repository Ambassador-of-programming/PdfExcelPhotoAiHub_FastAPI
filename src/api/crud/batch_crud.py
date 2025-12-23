"""
CRUD операции для работы с batch'ами проектов
"""

from sqlalchemy.orm import Session

from src.api.models.models import ProjectBatch
from src.api.models.schemas import ProjectBatchCreate


class ProjectBatchCRUD:
    """CRUD операции для модели ProjectBatch"""

    @staticmethod
    def create(db: Session, batch: ProjectBatchCreate) -> ProjectBatch:
        """Создать новый batch"""
        db_batch = ProjectBatch(**batch.dict())
        db.add(db_batch)
        db.commit()
        db.refresh(db_batch)
        return db_batch

    @staticmethod
    def get_by_id(db: Session, batch_id: int) -> ProjectBatch | None:
        """Получить batch по ID"""
        return db.query(ProjectBatch).filter(ProjectBatch.id == batch_id).first()

    @staticmethod
    def get_by_project_and_batch_id(
        db: Session, project_id: int, batch_id: str
    ) -> ProjectBatch | None:
        """Получить batch по project_id и batch_id"""
        return (
            db.query(ProjectBatch)
            .filter(
                ProjectBatch.project_id == project_id, ProjectBatch.batch_id == batch_id
            )
            .first()
        )

    @staticmethod
    def get_by_project(
        db: Session, project_id: int, skip: int = 0, limit: int = 100
    ) -> list[ProjectBatch]:
        """Получить все batch'и проекта"""
        return (
            db.query(ProjectBatch)
            .filter(ProjectBatch.project_id == project_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    @staticmethod
    def get_pending_batches(db: Session, project_id: int) -> list[ProjectBatch]:
        """Получить все pending batch'и проекта"""
        return (
            db.query(ProjectBatch)
            .filter(
                ProjectBatch.project_id == project_id, ProjectBatch.status == "pending"
            )
            .all()
        )

    @staticmethod
    def update_status(
        db: Session, batch_id: int, status: str, response: str = None, error: str = None
    ) -> ProjectBatch | None:
        """Обновить статус batch'а"""
        db_batch = db.query(ProjectBatch).filter(ProjectBatch.id == batch_id).first()
        if not db_batch:
            return None

        db_batch.status = status
        if response:
            db_batch.ai_response = response
        if error:
            db_batch.error_message = error

        db.commit()
        db.refresh(db_batch)
        return db_batch

    @staticmethod
    def delete(db: Session, batch_id: int) -> bool:
        """Удалить batch"""
        db_batch = db.query(ProjectBatch).filter(ProjectBatch.id == batch_id).first()
        if not db_batch:
            return False

        db.delete(db_batch)
        db.commit()
        return True

    @staticmethod
    def get_progress(db: Session, project_id: int) -> dict:
        """Получить прогресс обработки batch'ей"""
        batches = (
            db.query(ProjectBatch).filter(ProjectBatch.project_id == project_id).all()
        )

        total = len(batches)
        completed = len([b for b in batches if b.status == "completed"])
        failed = len([b for b in batches if b.status == "failed"])
        in_progress = len([b for b in batches if b.status == "in_progress"])
        pending = len([b for b in batches if b.status == "pending"])

        return {
            "total": total,
            "completed": completed,
            "failed": failed,
            "in_progress": in_progress,
            "pending": pending,
            "percentage": (completed / total * 100) if total > 0 else 0,
        }
