"""
Вспомогательные функции для работы с Excel файлами
"""

import tempfile
from pathlib import Path


async def read_and_cleanup_excel(
    file, async_read_function, row_number: int = 2, columns: list[int] | None = None
) -> str:
    """
    Загружает Excel файл, читает данные и удаляет временный файл

    Args:
        file: Загруженный файл UploadFile
        async_read_function: Асинхронная функция для чтения Excel (read_excel_row_as_text)
        row_number: Номер строки для чтения
        columns: Список номеров столбцов

    Returns:
        Строка с данными из Excel

    Raises:
        Exception: Если не удалось прочитать данные
    """
    if columns is None:
        columns = [2, 3, 4]  # По умолчанию: Условие, Категория, Параграф

    # Сохраняем файл во временную директорию
    with tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx") as tmp_file:
        contents = await file.read()
        tmp_file.write(contents)
        tmp_path = tmp_file.name

    try:
        # Читаем строку из Excel
        row_text = await async_read_function(
            file_path=tmp_path, row_number=row_number, columns=columns
        )

        if not row_text:
            raise Exception("Не удалось прочитать данные из Excel")

        return row_text

    finally:
        # Удаляем временный файл
        tmp_path_obj = Path(tmp_path)
        if tmp_path_obj.exists():
            try:
                tmp_path_obj.unlink()
            except Exception as e:
                print(f"⚠️ Ошибка при удалении временного файла: {e}")


def prepare_excel_columns(
    col_2: bool = True, col_3: bool = True, col_4: bool = True
) -> list[int]:
    """
    Подготавливает список столбцов для чтения из Excel на основе флагов

    Args:
        col_2: Включить столбец 2 (Условие)
        col_3: Включить столбец 3 (Категория)
        col_4: Включить столбец 4 (Параграф)

    Returns:
        Список номеров столбцов
    """
    excel_columns = []
    if col_2:
        excel_columns.append(2)
    if col_3:
        excel_columns.append(3)
    if col_4:
        excel_columns.append(4)

    # Если все false, используем по умолчанию
    if not excel_columns:
        excel_columns = [2, 3, 4]

    return excel_columns


def format_excel_data_for_prompt(
    excel_data: str, prompt_text: str = "", row_number: int = 2, use_pdf: bool = False
) -> str:
    """
    Формирует финальный промпт из Excel данных и текста промпта

    Args:
        excel_data: Данные из Excel
        prompt_text: Текст промпта из БД
        row_number: Номер строки в Excel
        use_pdf: Использоваться ли PDF

    Returns:
        Полный промпт для отправки в ИИ
    """
    if prompt_text.strip():
        # Если промпт указан, объединяем его с данными Excel
        return f"{prompt_text}\n\n=== Данные задачи (строка {row_number}) ===\n{excel_data}"
    elif use_pdf:
        # Если используется PDF, указываем это
        return f"Обработайте данные из книги согласно следующей задаче:\n\n{excel_data}"
    else:
        # Только данные из Excel
        return f"Решите задачу:\n\n{excel_data}"
