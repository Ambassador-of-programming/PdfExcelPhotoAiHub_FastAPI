# Utils package

# PDF Format Helpers
# Batch Processor
from .batch_processor import BatchProcessor

# Claude Helpers
from .claude_helpers import send_request_with_images

# Download Handlers
from .download_handlers import add_download_url_to_book, add_download_url_to_compressed

# Excel Helpers
from .excel_helpers import (
    format_excel_data_for_prompt,
    prepare_excel_columns,
    read_and_cleanup_excel,
)

# Excel Loader
from .excel_loader import ExcelLoader

# File Helpers
from .file_helpers import (
    cleanup_temporary_directory,
    delete_file_safely,
    get_file_info,
    setup_directories,
)

# Image Collector
from .image_collector import ImageCollector

# Image Helpers
from .image_helpers import (
    encode_image,
    get_media_type,
    get_supported_formats,
    is_valid_image_file,
)

# LaTeX Compiler
from .latex_compiler import LaTeXCompiler
from .pdf_format_helpers import (
    create_pdf_latex_format,
    create_pdf_txt_format,
    generate_pdf_by_format,
)

# Project Setup Manager
from .project_setup import ProjectSetupManager, project_setup

__all__ = [
    # PDF Format
    "create_pdf_txt_format",
    "create_pdf_latex_format",
    "generate_pdf_by_format",
    # Download Handlers
    "add_download_url_to_book",
    "add_download_url_to_compressed",
    # File Helpers
    "setup_directories",
    "delete_file_safely",
    "cleanup_temporary_directory",
    "get_file_info",
    # Excel Helpers
    "read_and_cleanup_excel",
    "prepare_excel_columns",
    "format_excel_data_for_prompt",
    # Claude Helpers
    "send_request_with_images",
    # Image Helpers
    "encode_image",
    "get_media_type",
    "is_valid_image_file",
    "get_supported_formats",
    # Excel Loader
    "ExcelLoader",
    # Image Collector
    "ImageCollector",
    # Batch Processor
    "BatchProcessor",
    # LaTeX Compiler
    "LaTeXCompiler",
    # Project Setup
    "ProjectSetupManager",
    "project_setup",
]
