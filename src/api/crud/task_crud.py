"""
CRUD операции для работы с задачами проектов
"""

from sqlalchemy.orm import Session

from src.api.models.models import ProjectTask
from src.api.models.schemas import ProjectTaskCreate


class ProjectTaskCRUD:
    """CRUD операции для модели ProjectTask"""

    @staticmethod
    def create(db: Session, task: ProjectTaskCreate) -> ProjectTask:
        """Создать новую задачу"""
        db_task = ProjectTask(**task.dict())
        db.add(db_task)
        db.commit()
        db.refresh(db_task)
        return db_task

    @staticmethod
    def create_bulk(db: Session, tasks: list[ProjectTaskCreate]) -> list[ProjectTask]:
        """Создать несколько задач сразу"""
        db_tasks = [ProjectTask(**task.dict()) for task in tasks]
        db.add_all(db_tasks)
        db.commit()
        for task in db_tasks:
            db.refresh(task)
        return db_tasks

    @staticmethod
    def get_by_id(db: Session, task_id: int) -> ProjectTask | None:
        """Получить задачу по ID"""
        return db.query(ProjectTask).filter(ProjectTask.id == task_id).first()

    @staticmethod
    def get_by_task_id(
        db: Session, project_id: int, task_id: str
    ) -> ProjectTask | None:
        """Получить задачу по project_id и task_id"""
        return (
            db.query(ProjectTask)
            .filter(
                ProjectTask.project_id == project_id, ProjectTask.task_id == task_id
            )
            .first()
        )

    @staticmethod
    def get_by_batch(db: Session, project_id: int, batch_id: str) -> list[ProjectTask]:
        """Получить все задачи конкретного batch'а"""
        return (
            db.query(ProjectTask)
            .filter(
                ProjectTask.project_id == project_id, ProjectTask.batch_id == batch_id
            )
            .all()
        )

    @staticmethod
    def get_by_project(
        db: Session, project_id: int, skip: int = 0, limit: int = 100
    ) -> list[ProjectTask]:
        """Получить все задачи проекта"""
        return (
            db.query(ProjectTask)
            .filter(ProjectTask.project_id == project_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    @staticmethod
    def update_solution(
        db: Session,
        task_id: int,
        solution: str,
        status: str = "completed",
        confidence: str | None = None,
    ) -> ProjectTask | None:
        """Обновить решение задачи"""
        db_task = db.query(ProjectTask).filter(ProjectTask.id == task_id).first()
        if not db_task:
            return None

        db_task.solution = solution
        db_task.status = status
        if confidence:
            db_task.confidence = confidence

        db.commit()
        db.refresh(db_task)
        return db_task

    @staticmethod
    def update_status(
        db: Session, task_id: int, status: str, comment: str = None
    ) -> ProjectTask | None:
        """Обновить статус задачи"""
        db_task = db.query(ProjectTask).filter(ProjectTask.id == task_id).first()
        if not db_task:
            return None

        db_task.status = status
        if comment:
            db_task.comment = comment

        db.commit()
        db.refresh(db_task)
        return db_task

    @staticmethod
    def delete(db: Session, task_id: int) -> bool:
        """Удалить задачу"""
        db_task = db.query(ProjectTask).filter(ProjectTask.id == task_id).first()
        if not db_task:
            return False

        db.delete(db_task)
        db.commit()
        return True

    @staticmethod
    def get_pending_tasks(
        db: Session, project_id: int, batch_id: str
    ) -> list[ProjectTask]:
        """Получить все pending задачи batch'а"""
        return (
            db.query(ProjectTask)
            .filter(
                ProjectTask.project_id == project_id,
                ProjectTask.batch_id == batch_id,
                ProjectTask.status == "pending",
            )
            .all()
        )

    @staticmethod
    def get_batch_statistics(db: Session, project_id: int, batch_id: str) -> dict:
        """Получить статистику по batch'у"""
        tasks = (
            db.query(ProjectTask)
            .filter(
                ProjectTask.project_id == project_id, ProjectTask.batch_id == batch_id
            )
            .all()
        )

        total = len(tasks)
        completed = len([t for t in tasks if t.status == "completed"])
        failed = len([t for t in tasks if t.status == "failed"])
        pending = len([t for t in tasks if t.status == "pending"])
        high_confidence = len([t for t in tasks if t.confidence == "high"])

        return {
            "total": total,
            "completed": completed,
            "failed": failed,
            "pending": pending,
            "high_confidence": high_confidence,
            "completion_percentage": (completed / total * 100) if total > 0 else 0,
        }
