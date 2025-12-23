from sqlalchemy.orm import Session

from src.api.models.models import AIRequest, CompressedPDF, PDFBook, Prompt
from src.api.models.schemas import (
    CompressedPDFCreate,
    CompressedPDFUpdate,
    PDFBookCreate,
    PDFBookUpdate,
    PromptCreate,
    PromptUpdate,
)


# CRUD операции для PDF книг
class PDFBookCRUD:
    @staticmethod
    def create(db: Session, book: PDFBookCreate) -> PDFBook:
        """Создать новую PDF книгу"""
        db_book = PDFBook(**book.dict())
        db.add(db_book)
        db.commit()
        db.refresh(db_book)
        return db_book

    @staticmethod
    def get_by_id(db: Session, book_id: int) -> PDFBook | None:
        """Получить книгу по ID"""
        return db.query(PDFBook).filter(PDFBook.id == book_id).first()

    @staticmethod
    def get_all(db: Session, skip: int = 0, limit: int = 100) -> list[PDFBook]:
        """Получить все книги с пагинацией"""
        return db.query(PDFBook).offset(skip).limit(limit).all()

    @staticmethod
    def get_by_title(db: Session, title: str) -> PDFBook | None:
        """Получить книгу по названию"""
        return db.query(PDFBook).filter(PDFBook.title == title).first()

    @staticmethod
    def update(db: Session, book_id: int, book_update: PDFBookUpdate) -> PDFBook | None:
        """Обновить информацию о книге"""
        db_book = db.query(PDFBook).filter(PDFBook.id == book_id).first()
        if not db_book:
            return None

        update_data = book_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_book, field, value)

        db.commit()
        db.refresh(db_book)
        return db_book

    @staticmethod
    def delete(db: Session, book_id: int) -> bool:
        """Удалить книгу"""
        db_book = db.query(PDFBook).filter(PDFBook.id == book_id).first()
        if not db_book:
            return False

        db.delete(db_book)
        db.commit()
        return True


# CRUD операции для промптов
class PromptCRUD:
    @staticmethod
    def create(db: Session, prompt: PromptCreate) -> Prompt:
        """Создать новый промпт"""
        db_prompt = Prompt(**prompt.dict())
        db.add(db_prompt)
        db.commit()
        db.refresh(db_prompt)
        return db_prompt

    @staticmethod
    def get_by_id(db: Session, prompt_id: int) -> Prompt | None:
        """Получить промпт по ID"""
        return db.query(Prompt).filter(Prompt.id == prompt_id).first()

    @staticmethod
    def get_all(
        db: Session, skip: int = 0, limit: int = 100, category: str | None = None
    ) -> list[Prompt]:
        """Получить все промпты с пагинацией и фильтрацией по категории"""
        query = db.query(Prompt)
        if category:
            query = query.filter(Prompt.category == category)
        return query.offset(skip).limit(limit).all()

    @staticmethod
    def get_by_category(db: Session, category: str) -> list[Prompt]:
        """Получить все промпты определенной категории"""
        return db.query(Prompt).filter(Prompt.category == category).all()

    @staticmethod
    def update(
        db: Session, prompt_id: int, prompt_update: PromptUpdate
    ) -> Prompt | None:
        """Обновить промпт"""
        db_prompt = db.query(Prompt).filter(Prompt.id == prompt_id).first()
        if not db_prompt:
            return None

        update_data = prompt_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_prompt, field, value)

        db.commit()
        db.refresh(db_prompt)
        return db_prompt

    @staticmethod
    def delete(db: Session, prompt_id: int) -> bool:
        """Удалить промпт"""
        db_prompt = db.query(Prompt).filter(Prompt.id == prompt_id).first()
        if not db_prompt:
            return False

        db.delete(db_prompt)
        db.commit()
        return True


# CRUD операции для запросов к ИИ
class AIRequestCRUD:
    @staticmethod
    def create(
        db: Session, book_id: int, prompt_id: int, model: str, status: str = "pending"
    ) -> AIRequest:
        """Создать новый запрос к ИИ"""
        db_request = AIRequest(
            book_id=book_id, prompt_id=prompt_id, model=model, status=status
        )
        db.add(db_request)
        db.commit()
        db.refresh(db_request)
        return db_request

    @staticmethod
    def get_by_id(db: Session, request_id: int) -> AIRequest | None:
        """Получить запрос по ID"""
        return db.query(AIRequest).filter(AIRequest.id == request_id).first()

    @staticmethod
    def get_all(db: Session, skip: int = 0, limit: int = 100) -> list[AIRequest]:
        """Получить все запросы с пагинацией"""
        return db.query(AIRequest).offset(skip).limit(limit).all()

    @staticmethod
    def update(db: Session, request_id: int, **kwargs) -> AIRequest | None:
        """Обновить запрос к ИИ"""
        db_request = db.query(AIRequest).filter(AIRequest.id == request_id).first()
        if not db_request:
            return None

        for field, value in kwargs.items():
            if hasattr(db_request, field):
                setattr(db_request, field, value)

        db.commit()
        db.refresh(db_request)
        return db_request

    @staticmethod
    def delete(db: Session, request_id: int) -> bool:
        """Удалить запрос"""
        db_request = db.query(AIRequest).filter(AIRequest.id == request_id).first()
        if not db_request:
            return False

        db.delete(db_request)
        db.commit()
        return True


# CRUD операции для сжатых PDF
class CompressedPDFCRUD:
    @staticmethod
    def create(db: Session, compressed_pdf: CompressedPDFCreate) -> CompressedPDF:
        """Создать запись о сжатом PDF"""
        db_compressed = CompressedPDF(**compressed_pdf.dict())
        db.add(db_compressed)
        db.commit()
        db.refresh(db_compressed)
        return db_compressed

    @staticmethod
    def get_by_id(db: Session, compressed_id: int) -> CompressedPDF | None:
        """Получить сжатый PDF по ID"""
        return db.query(CompressedPDF).filter(CompressedPDF.id == compressed_id).first()

    @staticmethod
    def get_by_original_book_id(db: Session, book_id: int) -> list[CompressedPDF]:
        """Получить все сжатые версии оригинальной книги"""
        return (
            db.query(CompressedPDF)
            .filter(CompressedPDF.original_book_id == book_id)
            .all()
        )

    @staticmethod
    def get_all(db: Session, skip: int = 0, limit: int = 100) -> list[CompressedPDF]:
        """Получить все сжатые PDF с пагинацией"""
        return db.query(CompressedPDF).offset(skip).limit(limit).all()

    @staticmethod
    def update(
        db: Session, compressed_id: int, compressed_update: CompressedPDFUpdate
    ) -> CompressedPDF | None:
        """Обновить информацию о сжатом PDF"""
        db_compressed = (
            db.query(CompressedPDF).filter(CompressedPDF.id == compressed_id).first()
        )
        if not db_compressed:
            return None

        update_data = compressed_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_compressed, field, value)

        db.commit()
        db.refresh(db_compressed)
        return db_compressed

    @staticmethod
    def delete(db: Session, compressed_id: int) -> bool:
        """Удалить запись о сжатом PDF"""
        db_compressed = (
            db.query(CompressedPDF).filter(CompressedPDF.id == compressed_id).first()
        )
        if not db_compressed:
            return False

        db.delete(db_compressed)
        db.commit()
        return True
