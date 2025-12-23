from datetime import datetime

from pydantic import BaseModel, Field


# Схемы для PDF книг
class PDFBookBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255, description="Название книги")
    file_name: str = Field(..., min_length=1, max_length=255, description="Имя файла")
    file_path: str = Field(
        ..., min_length=1, max_length=500, description="Путь к файлу"
    )
    file_size: int | None = Field(None, description="Размер файла в байтах")
    description: str | None = Field(None, description="Описание книги")


class PDFBookCreate(PDFBookBase):
    pass


class PDFBookUpdate(BaseModel):
    title: str | None = Field(None, min_length=1, max_length=255)
    description: str | None = None


class PDFBookResponse(PDFBookBase):
    id: int
    download_url: str | None = Field(None, description="URL для прямого скачивания PDF")
    created_at: datetime
    updated_at: datetime | None = None

    class Config:
        from_attributes = True


# Схемы для промптов
class PromptBase(BaseModel):
    title: str = Field(
        ..., min_length=1, max_length=255, description="Название промпта"
    )
    content: str = Field(..., min_length=1, description="Содержание промпта")
    category: str | None = Field(None, max_length=100, description="Категория промпта")


class PromptCreate(PromptBase):
    pass


class PromptUpdate(BaseModel):
    title: str | None = Field(None, min_length=1, max_length=255)
    content: str | None = Field(None, min_length=1)
    category: str | None = Field(None, max_length=100)


class PromptResponse(PromptBase):
    id: int
    created_at: datetime
    updated_at: datetime | None = None

    class Config:
        from_attributes = True


# Схемы для запросов к ИИ
class AIRequestCreate(BaseModel):
    book_id: int = Field(..., description="ID книги PDF")
    prompt_id: int = Field(..., description="ID промпта")
    model: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Модель ИИ (например, openai/gpt-5.1)",
    )


class AIRequestWithExcelCreate(BaseModel):
    """Схема для запроса к ИИ с Excel файлом"""

    prompt_id: int = Field(..., description="ID промпта")
    model: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Модель ИИ (например, openai/gpt-5.1)",
    )
    excel_row_number: int = Field(default=2, description="Номер строки в Excel файле")
    excel_columns: list[int] | None = Field(
        default=[2, 3, 4], description="Номера столбцов для извлечения"
    )


class AIRequestResponse(BaseModel):
    id: int
    book_id: int
    prompt_id: int
    model: str
    ai_response: str | None = None
    result_pdf_path: str | None = None
    result_pdf_url: str | None = None
    status: str
    error_message: str | None = None
    created_at: datetime
    updated_at: datetime | None = None

    class Config:
        from_attributes = True


# Схемы для сжатых PDF
class CompressedPDFBase(BaseModel):
    original_book_id: int = Field(..., description="ID оригинальной PDF книги")
    compressed_file_path: str = Field(..., description="Путь к сжатому файлу")
    compressed_file_name: str = Field(..., description="Имя сжатого файла")
    original_size: int = Field(..., description="Размер исходного файла в байтах")
    compressed_size: int = Field(..., description="Размер сжатого файла в байтах")
    compression_ratio: str = Field(..., description="Процент сжатия (например, 45.5%)")
    compression_level: str = Field(
        default="medium", description="Уровень сжатия: low, medium, high"
    )


class CompressedPDFCreate(CompressedPDFBase):
    pass


class CompressedPDFUpdate(BaseModel):
    compression_level: str | None = None


class CompressedPDFResponse(CompressedPDFBase):
    id: int
    download_url: str | None = Field(
        None, description="URL для прямого скачивания сжатого PDF"
    )
    created_at: datetime
    updated_at: datetime | None = None

    class Config:
        from_attributes = True


# ========== НОВЫЕ СХЕМЫ ДЛЯ СИСТЕМЫ РЕШЕБНИКОВ ==========


class ProjectBase(BaseModel):
    name: str = Field(
        ..., min_length=1, max_length=100, description="Project ID (geo7a, math6v)"
    )
    title: str = Field(
        ..., min_length=1, max_length=255, description="Название проекта"
    )
    description: str | None = Field(None, description="Описание проекта")
    subject: str = Field(..., description="Предмет (Геометрия, Математика)")
    grade: str = Field(..., description="Класс (7, 8, 9)")
    author: str | None = Field(None, description="Автор учебника")
    excel_path: str = Field(..., description="Путь к master.xlsx")
    textbook_dir: str = Field(..., description="Путь к папке textbook/")
    competitor_dir: str | None = Field(None, description="Путь к папке competitor/")
    output_dir: str = Field(..., description="Путь к папке output/")


class ProjectCreate(ProjectBase):
    pass


class ProjectUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    status: str | None = None


class ProjectResponse(ProjectBase):
    id: int
    status: str
    total_batches: int
    completed_batches: int
    failed_batches: int
    total_tasks: int
    created_at: datetime
    updated_at: datetime | None = None

    class Config:
        from_attributes = True


class ProjectBatchBase(BaseModel):
    project_id: int
    batch_id: str = Field(..., description="ID batch (Гл.I §1)")
    title: str = Field(..., description="Название параграфа")
    page_from: int | None = None
    page_to: int | None = None
    task_count: int = 0


class ProjectBatchCreate(ProjectBatchBase):
    pass


class ProjectBatchResponse(ProjectBatchBase):
    id: int
    status: str
    ai_response: str | None = None
    error_message: str | None = None
    created_at: datetime
    updated_at: datetime | None = None

    class Config:
        from_attributes = True


class ProjectTaskBase(BaseModel):
    project_id: int
    batch_id: str
    task_id: str = Field(..., description="Task ID (GEO7-001)")
    task_number: str = Field(..., description="Номер задачи (1, 1.1, В5)")
    section: str | None = None
    paragraph: str | None = None
    category: str | None = None
    complexity: str | None = None
    task_type: str | None = None
    condition: str = Field(..., description="Текст условия")
    answer: str | None = None
    pages: str | None = None
    png_textbook: str | None = None
    png_competitor: str | None = None


class ProjectTaskCreate(ProjectTaskBase):
    pass


class ProjectTaskResponse(ProjectTaskBase):
    id: int
    has_figure: bool
    solution: str | None = None
    status: str
    confidence: str | None = None
    comment: str | None = None
    created_at: datetime
    updated_at: datetime | None = None

    class Config:
        from_attributes = True


class ProjectTheoryBase(BaseModel):
    project_id: int
    batch_id: str
    title: str
    page_from: int | None = None
    page_to: int | None = None
    task_count: int = 0
    theory_text: str | None = None


class ProjectTheoryCreate(ProjectTheoryBase):
    pass


class ProjectTheoryResponse(ProjectTheoryBase):
    id: int
    status: str
    created_at: datetime
    updated_at: datetime | None = None

    class Config:
        from_attributes = True
