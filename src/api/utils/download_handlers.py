"""
Вспомогательные функции для добавления URL скачивания к объектам
"""

from typing import Any


def add_download_url_to_book(book: Any) -> Any:
    """
    Добавляет URL скачивания к объекту книги

    Args:
        book: Объект книги из БД

    Returns:
        Объект книги с добавленным URL
    """
    if book.file_name:
        book.download_url = f"/books_download/{book.file_name}"
    else:
        book.download_url = None
    return book


def add_download_url_to_compressed(compressed: Any) -> Any:
    """
    Добавляет URL скачивания к сжатому файлу

    Args:
        compressed: Объект сжатого PDF из БД

    Returns:
        Объект с добавленным URL
    """
    if compressed.compressed_file_name:
        compressed.download_url = (
            f"/compressed_download/{compressed.compressed_file_name}"
        )
    else:
        compressed.download_url = None
    return compressed
