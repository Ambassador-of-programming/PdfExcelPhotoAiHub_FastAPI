"""
Вспомогательные функции для работы с изображениями
"""

import base64
from pathlib import Path


def encode_image(image_path: str) -> str:
    """
    Конвертирует изображение в base64

    Args:
        image_path: Путь к файлу изображения

    Returns:
        Base64 закодированное изображение

    Raises:
        FileNotFoundError: Если файл не найден
        IOError: Если не удалось прочитать файл
    """
    with open(image_path, "rb") as image_file:
        return base64.standard_b64encode(image_file.read()).decode("utf-8")


def get_media_type(image_path: str) -> str:
    """
    Определяет MIME тип изображения по расширению файла

    Args:
        image_path: Путь к файлу изображения

    Returns:
        MIME тип изображения (например, 'image/jpeg')
    """
    suffix = Path(image_path).suffix.lower()
    media_types = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".gif": "image/gif",
        ".webp": "image/webp",
    }
    return media_types.get(suffix, "image/jpeg")


def is_valid_image_file(filename: str) -> bool:
    """
    Проверяет, является ли файл поддерживаемым изображением

    Args:
        filename: Имя файла

    Returns:
        True если файл - поддерживаемое изображение
    """
    suffix = Path(filename).suffix.lower()
    return suffix in [".jpg", ".jpeg", ".png", ".gif", ".webp"]


def get_supported_formats() -> list:
    """
    Возвращает список поддерживаемых форматов изображений

    Returns:
        Список расширений файлов
    """
    return [".jpg", ".jpeg", ".png", ".gif", ".webp"]
