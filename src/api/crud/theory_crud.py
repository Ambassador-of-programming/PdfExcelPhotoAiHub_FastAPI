"""
CRUD операции для работы с теорией проектов
"""

from sqlalchemy.orm import Session

from src.api.models.models import ProjectTheory
from src.api.models.schemas import ProjectTheoryCreate


class ProjectTheoryCRUD:
    """CRUD операции для модели ProjectTheory"""

    @staticmethod
    def create(db: Session, theory: ProjectTheoryCreate) -> ProjectTheory:
        """Создать новую запись теории"""
        db_theory = ProjectTheory(**theory.dict())
        db.add(db_theory)
        db.commit()
        db.refresh(db_theory)
        return db_theory

    @staticmethod
    def create_bulk(
        db: Session, theories: list[ProjectTheoryCreate]
    ) -> list[ProjectTheory]:
        """Создать несколько записей теории сразу"""
        db_theories = [ProjectTheory(**theory.dict()) for theory in theories]
        db.add_all(db_theories)
        db.commit()
        for theory in db_theories:
            db.refresh(theory)
        return db_theories

    @staticmethod
    def get_by_id(db: Session, theory_id: int) -> ProjectTheory | None:
        """Получить теорию по ID"""
        return db.query(ProjectTheory).filter(ProjectTheory.id == theory_id).first()

    @staticmethod
    def get_by_batch_id(
        db: Session, project_id: int, batch_id: str
    ) -> ProjectTheory | None:
        """Получить теорию по batch_id"""
        return (
            db.query(ProjectTheory)
            .filter(
                ProjectTheory.project_id == project_id,
                ProjectTheory.batch_id == batch_id,
            )
            .first()
        )

    @staticmethod
    def get_by_project(
        db: Session, project_id: int, skip: int = 0, limit: int = 100
    ) -> list[ProjectTheory]:
        """Получить все записи теории проекта"""
        return (
            db.query(ProjectTheory)
            .filter(ProjectTheory.project_id == project_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    @staticmethod
    def update(
        db: Session,
        theory_id: int,
        title: str | None = None,
        theory_text: str | None = None,
        status: str | None = None,
    ) -> ProjectTheory | None:
        """Обновить теорию"""
        db_theory = (
            db.query(ProjectTheory).filter(ProjectTheory.id == theory_id).first()
        )
        if not db_theory:
            return None

        if title:
            db_theory.title = title
        if theory_text:
            db_theory.theory_text = theory_text
        if status:
            db_theory.status = status

        db.commit()
        db.refresh(db_theory)
        return db_theory

    @staticmethod
    def delete(db: Session, theory_id: int) -> bool:
        """Удалить теорию"""
        db_theory = (
            db.query(ProjectTheory).filter(ProjectTheory.id == theory_id).first()
        )
        if not db_theory:
            return False

        db.delete(db_theory)
        db.commit()
        return True
