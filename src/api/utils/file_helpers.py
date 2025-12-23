"""
Вспомогательные функции для работы с файлами и директориями
"""

import shutil
from pathlib import Path


def setup_directories() -> tuple[Path, Path]:
    """
    Создает и инициализирует необходимые директории для работы приложения

    Returns:
        Кортеж (UPLOAD_DIR, RESULTS_DIR)
    """
    UPLOAD_DIR = Path("book")
    UPLOAD_DIR.mkdir(exist_ok=True)

    RESULTS_DIR = Path("results_pdf")
    RESULTS_DIR.mkdir(exist_ok=True)

    return UPLOAD_DIR, RESULTS_DIR


def delete_file_safely(file_path: Path) -> tuple[bool, str | None]:
    """
    Безопасно удаляет файл

    Args:
        file_path: Путь к файлу

    Returns:
        Кортеж (успех: bool, сообщение об ошибке: str или None)
    """
    if not isinstance(file_path, Path):
        file_path = Path(file_path)

    try:
        if file_path.exists():
            file_path.unlink()
            return True, None
        else:
            return False, f"Файл не найден: {file_path}"
    except Exception as e:
        return False, f"Ошибка при удалении файла {file_path}: {str(e)}"


def cleanup_temporary_directory(tmpdir: str) -> tuple[bool, str | None]:
    """
    Удаляет временную директорию с игнорированием ошибок

    Args:
        tmpdir: Путь к временной директории

    Returns:
        Кортеж (успех: bool, сообщение об ошибке: str или None)
    """
    if tmpdir and Path(tmpdir).exists():
        try:
            shutil.rmtree(tmpdir, ignore_errors=True)
            return True, None
        except Exception as e:
            return False, f"Ошибка при удалении временной директории: {str(e)}"
    return True, None


def get_file_info(file_path: Path) -> dict:
    """
    Получает информацию о файле

    Args:
        file_path: Путь к файлу

    Returns:
        Словарь с информацией о файле (размер, существование и т.д.)
    """
    if not isinstance(file_path, Path):
        file_path = Path(file_path)

    return {
        "exists": file_path.exists(),
        "is_file": file_path.is_file(),
        "size": file_path.stat().st_size if file_path.exists() else 0,
        "name": file_path.name,
        "path": str(file_path),
        "stem": file_path.stem,
        "suffix": file_path.suffix,
    }
