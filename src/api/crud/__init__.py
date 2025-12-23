from src.api.crud.batch_crud import ProjectBatchCRUD
from src.api.crud.crud import AIRequestCRUD, CompressedPDFCRUD, PDFBookCRUD, PromptCRUD
from src.api.crud.project_crud import ProjectCRUD
from src.api.crud.task_crud import ProjectTaskCRUD
from src.api.crud.theory_crud import ProjectTheoryCRUD

__all__ = [
    "PDFBookCRUD",
    "PromptCRUD",
    "AIRequestCRUD",
    "CompressedPDFCRUD",
    "ProjectCRUD",
    "ProjectBatchCRUD",
    "ProjectTaskCRUD",
    "ProjectTheoryCRUD",
]
