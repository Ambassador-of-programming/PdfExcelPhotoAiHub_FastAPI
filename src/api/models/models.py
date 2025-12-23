from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.sql import func

from src.database import Base


class PDFBook(Base):
    """Модель для хранения информации о PDF книгах"""

    __tablename__ = "pdf_books"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False, index=True)
    file_path = Column(String(500), nullable=False, unique=True)
    file_name = Column(String(255), nullable=False)
    file_size = Column(Integer, nullable=True)  # Размер файла в байтах
    description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<PDFBook(id={self.id}, title='{self.title}', file_name='{self.file_name}')>"


class Prompt(Base):
    """Модель для хранения промптов"""

    __tablename__ = "prompts"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False, index=True)
    content = Column(Text, nullable=False)
    category = Column(String(100), nullable=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return (
            f"<Prompt(id={self.id}, title='{self.title}', category='{self.category}')>"
        )


class AIRequest(Base):
    """Модель для хранения информации о запросах к ИИ"""

    __tablename__ = "ai_requests"

    id = Column(Integer, primary_key=True, index=True)
    book_id = Column(Integer, ForeignKey("pdf_books.id"), nullable=False, index=True)
    prompt_id = Column(Integer, ForeignKey("prompts.id"), nullable=False, index=True)
    model = Column(String(255), nullable=False, index=True)  # Модель ИИ
    ai_response = Column(Text, nullable=True)  # Ответ от ИИ
    result_pdf_path = Column(String(500), nullable=True)  # Путь к результирующему PDF
    result_pdf_url = Column(String(500), nullable=True)  # URL для доступа к PDF
    status = Column(
        String(50), nullable=False, default="pending", index=True
    )  # pending, success, error
    error_message = Column(Text, nullable=True)  # Сообщение об ошибке, если есть
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<AIRequest(id={self.id}, book_id={self.book_id}, prompt_id={self.prompt_id}, status='{self.status}')>"


class CompressedPDF(Base):
    """Модель для хранения информации о сжатых PDF книгах"""

    __tablename__ = "compressed_pdfs"

    id = Column(Integer, primary_key=True, index=True)
    original_book_id = Column(
        Integer, ForeignKey("pdf_books.id"), nullable=False, index=True
    )
    compressed_file_path = Column(String(500), nullable=False, unique=True)
    compressed_file_name = Column(String(255), nullable=False)
    original_size = Column(Integer, nullable=False)  # Размер исходного файла в байтах
    compressed_size = Column(Integer, nullable=False)  # Размер сжатого файла в байтах
    compression_ratio = Column(
        String(50), nullable=False
    )  # Процент сжатия (например, "45.5%")
    compression_level = Column(
        String(50), nullable=False, default="medium"
    )  # low, medium, high
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<CompressedPDF(id={self.id}, original_book_id={self.original_book_id}, compression_ratio={self.compression_ratio}%)>"


# ========== НОВЫЕ МОДЕЛИ ДЛЯ СИСТЕМЫ РЕШЕБНИКОВ ==========


class Project(Base):
    """Модель для хранения информации о проекте учебника"""

    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(
        String(100), nullable=False, unique=True, index=True
    )  # geo7a, math6v и т.д.
    title = Column(String(255), nullable=False)  # "Геометрия 7 класс Атанасян"
    description = Column(Text, nullable=True)
    subject = Column(String(50), nullable=False)  # Геометрия, Математика и т.д.
    grade = Column(String(20), nullable=False)  # 7, 8, 9 и т.д.
    author = Column(String(100), nullable=True)  # Атанасян, Виленкин и т.д.
    excel_path = Column(String(500), nullable=False)  # Путь к master.xlsx
    textbook_dir = Column(String(500), nullable=False)  # Путь к папке textbook/
    competitor_dir = Column(String(500), nullable=True)  # Путь к папке competitor/
    output_dir = Column(String(500), nullable=False)  # Путь к папке output/
    status = Column(
        String(50), nullable=False, default="pending", index=True
    )  # pending, in_progress, completed, failed
    total_batches = Column(Integer, default=0)
    completed_batches = Column(Integer, default=0)
    failed_batches = Column(Integer, default=0)
    total_tasks = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<Project(id={self.id}, name='{self.name}', status='{self.status}')>"


class ProjectBatch(Base):
    """Модель для хранения информации о batch'ах (параграфах)"""

    __tablename__ = "project_batches"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, index=True)
    batch_id = Column(String(50), nullable=False)  # Гл.I §1, Гл.II Доп и т.д.
    title = Column(String(255), nullable=False)  # Название параграфа
    page_from = Column(Integer, nullable=True)  # Начальная страница
    page_to = Column(Integer, nullable=True)  # Конечная страница
    task_count = Column(Integer, default=0)  # Количество задач в batch
    status = Column(
        String(50), nullable=False, default="pending", index=True
    )  # pending, in_progress, completed, failed
    ai_response = Column(Text, nullable=True)  # Ответ от Claude API
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<ProjectBatch(id={self.id}, batch_id='{self.batch_id}', status='{self.status}')>"


class ProjectTask(Base):
    """Модель для хранения информации о задачах проекта"""

    __tablename__ = "project_tasks"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, index=True)
    batch_id = Column(String(50), nullable=False, index=True)  # Связь с batch'ем
    task_id = Column(String(50), nullable=False)  # GEO7-001, MATH6V-1-001
    task_number = Column(String(20), nullable=False)  # 1, 1.1, В5
    section = Column(String(100), nullable=True)  # Раздел (глава)
    paragraph = Column(String(100), nullable=True)  # Параграф
    category = Column(String(50), nullable=True)  # основная/вопросы/доп/зпт
    complexity = Column(String(50), nullable=True)  # обычная/повышенная
    task_type = Column(
        String(50), nullable=True
    )  # вычисление/доказательство/построение
    condition = Column(Text, nullable=False)  # Полный текст условия
    answer = Column(Text, nullable=True)  # Ответ из учебника
    has_figure = Column(Boolean, default=False)  # Есть ли рисунок
    pages = Column(String(50), nullable=True)  # "25" или "25,26"
    png_textbook = Column(String(500), nullable=True)  # textbook/025.png
    png_competitor = Column(String(500), nullable=True)  # competitor/001.jpg
    solution = Column(Text, nullable=True)  # LaTeX решение
    status = Column(
        String(50), nullable=False, default="pending", index=True
    )  # pending, completed, failed
    confidence = Column(String(50), nullable=True)  # high, medium, low
    comment = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<ProjectTask(id={self.id}, task_id='{self.task_id}', status='{self.status}')>"


class ProjectTheory(Base):
    """Модель для хранения информации о теории (параграфах)"""

    __tablename__ = "project_theories"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, index=True)
    batch_id = Column(String(50), nullable=False, unique=True, index=True)  # Гл.I §1
    title = Column(String(255), nullable=False)  # Название параграфа
    page_from = Column(Integer, nullable=True)
    page_to = Column(Integer, nullable=True)
    task_count = Column(Integer, default=0)
    theory_text = Column(Text, nullable=True)  # Текст теории или ссылки на батчи
    status = Column(String(50), nullable=False, default="pending", index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<ProjectTheory(id={self.id}, batch_id='{self.batch_id}', title='{self.title}')>"
