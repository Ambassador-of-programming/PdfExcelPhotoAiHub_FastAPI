import os
import shutil
import tempfile
from datetime import datetime
from pathlib import Path

import requests
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from excel_reader import get_excel_structure, read_excel_row_as_text
from pdf_compression import compress_pdf
from src.api.crud.crud import AIRequestCRUD, CompressedPDFCRUD, PDFBookCRUD, PromptCRUD
from src.api.models.schemas import (
    AIRequestCreate,
    AIRequestResponse,
    CompressedPDFCreate,
    CompressedPDFResponse,
    PDFBookCreate,
    PDFBookResponse,
    PDFBookUpdate,
    PromptCreate,
    PromptResponse,
    PromptUpdate,
)
from src.api.services.ai_service import call_ai_model
from src.api.utils.download_handlers import (
    add_download_url_to_book,
    add_download_url_to_compressed,
)
from src.api.utils.file_helpers import (
    setup_directories,
)
from src.api.utils.pdf_format_helpers import generate_pdf_by_format
from src.api.utils.pdf_generator import create_pdf_from_text
from src.database import get_db, init_db

api = APIRouter()

# Настройка директорий
UPLOAD_DIR, RESULTS_DIR = setup_directories()


# ========== Роутеры для PDF книг ==========


@api.post("/books", response_model=PDFBookResponse, status_code=status.HTTP_201_CREATED)
async def create_book(
    title: str,
    description: str | None = None,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """Добавить новую PDF книгу"""
    # Сохраняем файл
    file_path = UPLOAD_DIR / file.filename

    # Проверяем, что файл не существует
    if file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Файл с именем {file.filename} уже существует",
        )

    # Сохраняем файл на диск
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    file_size = file_path.stat().st_size

    # Создаем запись в БД
    book_data = PDFBookCreate(
        title=title,
        file_name=file.filename,
        file_path=str(file_path),
        file_size=file_size,
        description=description,
    )

    book = PDFBookCRUD.create(db, book_data)
    return add_download_url_to_book(book)


@api.get("/books", response_model=list[PDFBookResponse])
def get_books(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Получить список всех PDF книг"""
    books = PDFBookCRUD.get_all(db, skip=skip, limit=limit)
    return [add_download_url_to_book(book) for book in books]


@api.get("/books/{book_id}", response_model=PDFBookResponse)
def get_book(book_id: int, db: Session = Depends(get_db)):
    """Получить информацию о книге по ID"""
    book = PDFBookCRUD.get_by_id(db, book_id)
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Книга с ID {book_id} не найдена",
        )
    return add_download_url_to_book(book)


@api.put("/books/{book_id}", response_model=PDFBookResponse)
def update_book(
    book_id: int, book_update: PDFBookUpdate, db: Session = Depends(get_db)
):
    """Обновить информацию о книге"""
    book = PDFBookCRUD.update(db, book_id, book_update)
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Книга с ID {book_id} не найдена",
        )
    return book


@api.delete("/books/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_book(book_id: int, db: Session = Depends(get_db)):
    """Удалить книгу"""
    # Получаем информацию о книге перед удалением
    book = PDFBookCRUD.get_by_id(db, book_id)
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Книга с ID {book_id} не найдена",
        )

    # Сначала удаляем все сжатые версии этой книги
    compressed_list = CompressedPDFCRUD.get_by_original_book_id(db, book_id)
    for compressed in compressed_list:
        # Удаляем файл с диска
        compressed_path = Path(compressed.compressed_file_path)
        if compressed_path.exists():
            try:
                compressed_path.unlink()
            except Exception as e:
                print(
                    f"Ошибка при удалении файла {compressed.compressed_file_path}: {e}"
                )

        # Удаляем запись из БД
        CompressedPDFCRUD.delete(db, compressed.id)

    # Удаляем оригинальный файл с диска
    file_path = Path(book.file_path)
    if file_path.exists():
        try:
            file_path.unlink()
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Ошибка при удалении файла: {str(e)}",
            )

    # Удаляем запись из БД
    success = PDFBookCRUD.delete(db, book_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ошибка при удалении книги из базы данных",
        )

    return None


# ========== Роутеры для сжатия PDF ==========


@api.post(
    "/books/{book_id}/compress",
    response_model=CompressedPDFResponse,
    status_code=status.HTTP_201_CREATED,
)
def compress_book_pdf(
    book_id: int, compression_level: str = "medium", db: Session = Depends(get_db)
):
    """
    Сжать PDF книгу и сохранить информацию в БД

    Args:
        book_id: ID книги для сжатия
        compression_level: Уровень сжатия - "low", "medium", "high"

    Returns:
        Информация о сжатом PDF с ссылкой на файл
    """
    # Получаем книгу из БД
    book = PDFBookCRUD.get_by_id(db, book_id)
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Книга с ID {book_id} не найдена",
        )

    # Проверяем, что файл существует
    input_path = Path(book.file_path)
    if not input_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Файл книги не найден: {book.file_path}",
        )

    # Генерируем путь для сжатого файла
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    compressed_filename = f"{input_path.stem}_compressed_{timestamp}{input_path.suffix}"
    compressed_path = input_path.parent / compressed_filename

    try:
        # Сжимаем PDF
        result = compress_pdf(
            input_path=str(input_path),
            output_path=str(compressed_path),
            compression_level=compression_level,
        )

        if not result["success"]:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Ошибка при сжатии: {result['message']}",
            )

        # Создаем запись в БД
        compressed_data = CompressedPDFCreate(
            original_book_id=book_id,
            compressed_file_path=str(compressed_path),
            compressed_file_name=compressed_filename,
            original_size=int(
                result["original_size_mb"] * 1024 * 1024
            ),  # Конвертируем в байты
            compressed_size=int(result["compressed_size_mb"] * 1024 * 1024),
            compression_ratio=f"{result['compression_ratio']}%",
            compression_level=compression_level,
        )

        compressed = CompressedPDFCRUD.create(db, compressed_data)
        return add_download_url_to_compressed(compressed)

    except Exception as e:
        # Удаляем сжатый файл если он был создан
        if compressed_path.exists():
            compressed_path.unlink()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка при обработке запроса: {str(e)}",
        )


@api.get("/books/{book_id}/compressed", response_model=list[CompressedPDFResponse])
def get_compressed_versions(book_id: int, db: Session = Depends(get_db)):
    """Получить все сжатые версии конкретной книги"""
    # Проверяем, что книга существует
    book = PDFBookCRUD.get_by_id(db, book_id)
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Книга с ID {book_id} не найдена",
        )

    compressed_list = CompressedPDFCRUD.get_by_original_book_id(db, book_id)
    return [add_download_url_to_compressed(c) for c in compressed_list]


@api.get("/compressed-books", response_model=list[CompressedPDFResponse])
def get_all_compressed_books(
    skip: int = 0, limit: int = 100, db: Session = Depends(get_db)
):
    """Получить список всех сжатых PDF книг"""
    compressed_list = CompressedPDFCRUD.get_all(db, skip=skip, limit=limit)
    return [add_download_url_to_compressed(c) for c in compressed_list]


@api.delete("/compressed-books/{compressed_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_compressed_book(compressed_id: int, db: Session = Depends(get_db)):
    """Удалить сжатую версию книги и файл"""
    # Получаем информацию о сжатом PDF перед удалением
    compressed = CompressedPDFCRUD.get_by_id(db, compressed_id)
    if not compressed:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Сжатая книга с ID {compressed_id} не найдена",
        )

    # Удаляем файл с диска
    file_path = Path(compressed.compressed_file_path)
    if file_path.exists():
        file_path.unlink()

    # Удаляем запись из БД
    success = CompressedPDFCRUD.delete(db, compressed_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ошибка при удалении сжатой книги",
        )

    return None


# ========== Роутеры для промптов ==========


@api.post(
    "/prompts", response_model=PromptResponse, status_code=status.HTTP_201_CREATED
)
def create_prompt(prompt: PromptCreate, db: Session = Depends(get_db)):
    """Добавить новый промпт"""
    return PromptCRUD.create(db, prompt)


@api.get("/prompts", response_model=list[PromptResponse])
def get_prompts(
    skip: int = 0,
    limit: int = 100,
    category: str | None = None,
    db: Session = Depends(get_db),
):
    """Получить список всех промптов с возможностью фильтрации по категории"""
    return PromptCRUD.get_all(db, skip=skip, limit=limit, category=category)


@api.get("/prompts/{prompt_id}", response_model=PromptResponse)
def get_prompt(prompt_id: int, db: Session = Depends(get_db)):
    """Получить промпт по ID"""
    prompt = PromptCRUD.get_by_id(db, prompt_id)
    if not prompt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Промпт с ID {prompt_id} не найден",
        )
    return prompt


@api.put("/prompts/{prompt_id}", response_model=PromptResponse)
def update_prompt(
    prompt_id: int, prompt_update: PromptUpdate, db: Session = Depends(get_db)
):
    """Обновить промпт"""
    prompt = PromptCRUD.update(db, prompt_id, prompt_update)
    if not prompt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Промпт с ID {prompt_id} не найден",
        )
    return prompt


@api.delete("/prompts/{prompt_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_prompt(prompt_id: int, db: Session = Depends(get_db)):
    """Удалить промпт"""
    success = PromptCRUD.delete(db, prompt_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Промпт с ID {prompt_id} не найден",
        )
    return None


@api.get("/prompts/category/{category}", response_model=list[PromptResponse])
def get_prompts_by_category(category: str, db: Session = Depends(get_db)):
    """Получить все промпты определенной категории"""
    return PromptCRUD.get_by_category(db, category)


# ========== Роутеры для запросов к ИИ ==========


@api.post(
    "/ai/process", response_model=AIRequestResponse, status_code=status.HTTP_201_CREATED
)
def process_ai_request(request: AIRequestCreate, db: Session = Depends(get_db)):
    """
    Обработать запрос к ИИ для анализа PDF книги с использованием промпта

    Принимает:
    - book_id: ID книги PDF
    - prompt_id: ID промпта
    - model: Модель ИИ (например, openai/gpt-5.1)

    Возвращает:
    - Информацию о запросе с ссылкой на результирующий PDF
    """
    # Получаем книгу из БД
    book = PDFBookCRUD.get_by_id(db, request.book_id)
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Книга с ID {request.book_id} не найдена",
        )

    # Проверяем, что файл существует
    book_path = Path(book.file_path)
    if not book_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Файл книги не найден: {book.file_path}",
        )

    # Получаем промпт из БД
    prompt = PromptCRUD.get_by_id(db, request.prompt_id)
    if not prompt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Промпт с ID {request.prompt_id} не найден",
        )

    # Создаем запись о запросе в БД со статусом "pending"
    ai_request = AIRequestCRUD.create(
        db=db,
        book_id=request.book_id,
        prompt_id=request.prompt_id,
        model=request.model,
        status="pending",
    )

    try:
        # Вызываем модель ИИ
        ai_response = call_ai_model(
            pdf_path=str(book_path), prompt_text=prompt.content, model=request.model
        )

        if not ai_response:
            raise Exception("ИИ не вернул ответ")

        # Генерируем имя файла для результата
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        result_filename = f"result_{ai_request.id}_{timestamp}.pdf"
        result_path = RESULTS_DIR / result_filename

        # Создаем PDF из ответа ИИ
        pdf_created = create_pdf_from_text(
            text=ai_response,
            output_path=str(result_path),
            title=f"Результат обработки: {book.title}",
        )

        if not pdf_created:
            raise Exception("Не удалось создать PDF файл")

        # Формируем URL для доступа к PDF (относительный путь)
        result_url = f"/results_pdf/{result_filename}"

        # Обновляем запись в БД со статусом "success"
        ai_request = AIRequestCRUD.update(
            db=db,
            request_id=ai_request.id,
            ai_response=ai_response,
            result_pdf_path=str(result_path),
            result_pdf_url=result_url,
            status="success",
        )

        return ai_request

    except Exception as e:
        # Обновляем запись в БД со статусом "error"
        error_message = str(e)
        AIRequestCRUD.update(
            db=db, request_id=ai_request.id, status="error", error_message=error_message
        )

        # Возвращаем ошибку клиенту
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка при обработке запроса: {error_message}",
        )


@api.get("/ai/requests", response_model=list[AIRequestResponse])
def get_ai_requests(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Получить список всех запросов к ИИ"""
    return AIRequestCRUD.get_all(db, skip=skip, limit=limit)


@api.get("/ai/requests/{request_id}", response_model=AIRequestResponse)
def get_ai_request(request_id: int, db: Session = Depends(get_db)):
    """Получить информацию о запросе к ИИ по ID"""
    ai_request = AIRequestCRUD.get_by_id(db, request_id)
    if not ai_request:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Запрос с ID {request_id} не найден",
        )
    return ai_request


@api.post("/ai/process-with-excel", status_code=status.HTTP_201_CREATED)
async def process_ai_request_with_excel(
    file: UploadFile = File(...),
    book_id: int | None = None,
    prompt_id: int | None = None,
    model: str = "openai/gpt-4",
    excel_row_number: int = 2,
    pdf_format: int = 1,
    col_2: bool = True,
    col_3: bool = True,
    col_4: bool = True,
    db: Session = Depends(get_db),
):
    """
    Обработать запрос к ИИ с использованием PDF книги и данных из Excel файла

    Args:
        file: Загруженный Excel файл с данными задач
        book_id: ID PDF книги для обработки (опционально)
        prompt_id: ID промпта из БД (его содержимое будет использоваться как шаблон)
        model: Модель ИИ для обработки (по умолчанию "openai/gpt-4")
        excel_row_number: Номер строки в Excel для извлечения данных задачи (по умолчанию 2)
        pdf_format: Формат генерации PDF (1 - текстовый/reportlab, 2 - LaTeX/pdflatex)
        col_2: Включить столбец 2 (Условие) - true/false
        col_3: Включить столбец 3 (Категория) - true/false
        col_4: Включить столбец 4 (Параграф) - true/false

    Returns:
        Результат обработки с ссылкой на PDF
    """
    try:
        # Строим список столбцов на основе переданных флагов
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

        # Проверяем корректность формата PDF
        if pdf_format not in [1, 2]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="pdf_format должен быть 1 (текстовый) или 2 (LaTeX)",
            )

        # Проверяем наличие книги если book_id указан
        book = None
        book_path = None
        if book_id:
            book = PDFBookCRUD.get_by_id(db, book_id)
            if not book:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Книга с ID {book_id} не найдена",
                )

            book_path = Path(book.file_path)
            if not book_path.exists():
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Файл книги не найден: {book.file_path}",
                )

        # Сохраняем файл во временную директорию
        with tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx") as tmp_file:
            contents = await file.read()
            tmp_file.write(contents)
            tmp_path = tmp_file.name

        try:
            # Читаем данные задачи из Excel
            excel_data = await read_excel_row_as_text(
                file_path=tmp_path, row_number=excel_row_number, columns=excel_columns
            )

            if not excel_data:
                raise Exception("Не удалось прочитать данные из Excel")

            # Получаем промпт из БД если указан
            prompt = None
            if prompt_id:
                prompt = PromptCRUD.get_by_id(db, prompt_id)
                if not prompt:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail=f"Промпт с ID {prompt_id} не найден",
                    )

            # Формируем промпт для ИИ
            if book and prompt:
                # Есть и книга, и промпт - используем оба
                prompt_text = f"{prompt.content}\n\n=== Данные задачи (строка {excel_row_number}) ===\n{excel_data}"
            elif book and not prompt:
                # Только книга - используем данные из Excel как задачу
                prompt_text = f"Обработайте данные из книги согласно следующей задаче:\n\n{excel_data}"
            elif not book and prompt:
                # Только промпт - используем его с данными Excel
                prompt_text = (
                    f"{prompt.content}\n\n=== Данные для обработки ===\n{excel_data}"
                )
            else:
                # Ничего нет - используем только данные Excel
                prompt_text = f"Решите задачу:\n\n{excel_data}"

            # Вызываем модель ИИ
            # Если есть book_path, передаем её, иначе пустую строку
            ai_response = call_ai_model(
                pdf_path=str(book_path) if book_path else "",
                prompt_text=prompt_text,
                model=model,
            )

            if not ai_response:
                raise Exception("ИИ не вернул ответ")

            # Генерируем имя файла для результата
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            format_name = "latex" if pdf_format == 2 else "txt"
            result_filename = (
                f"ai_excel_result_{excel_row_number}_{format_name}_{timestamp}.pdf"
            )
            result_path = RESULTS_DIR / result_filename

            print("=" * 80)
            print("DEBUG: Ответ ИИ")
            print(f" {ai_response}")
            # Создаем PDF в выбранном формате
            pdf_created = generate_pdf_by_format(
                text=ai_response,
                output_path=str(result_path),
                title=f"Результат обработки задачи (строка {excel_row_number})",
                format_type=pdf_format,
            )

            if not pdf_created:
                raise Exception("Не удалось создать PDF файл")

            # Формируем URL для доступа к PDF
            result_url = f"/results_pdf/{result_filename}"

            return {
                "success": True,
                "book_id": book_id,
                "book_title": book.title if book else None,
                "row_number": excel_row_number,
                "columns": excel_columns,
                "prompt_id": prompt_id,
                "model": model,
                "pdf_format": pdf_format,
                "pdf_format_name": "LaTeX (pdflatex)"
                if pdf_format == 2
                else "Текстовый (reportlab)",
                "excel_data": excel_data,
                "ai_response": ai_response,
                "result_pdf_url": result_url,
                "result_pdf_path": str(result_path),
                "status": "success",
            }

        finally:
            # Удаляем временный файл
            if Path(tmp_path).exists():
                Path(tmp_path).unlink()

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка при обработке: {str(e)}",
        )


# ========== Роутеры для работы с Excel файлами ==========


@api.post("/excel/structure")
async def get_excel_file_structure(file: UploadFile = File(...)):
    """
    Получить структуру Excel файла (заголовки, количество строк, листы)

    Возвращает информацию о файле без сохранения на диск
    """
    try:
        # Сохраняем файл во временную директорию
        with tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx") as tmp_file:
            contents = await file.read()
            tmp_file.write(contents)
            tmp_path = tmp_file.name

        try:
            # Получаем структуру файла
            structure = await get_excel_structure(tmp_path)
            return {"success": True, "data": structure}
        finally:
            # Удаляем временный файл
            if Path(tmp_path).exists():
                Path(tmp_path).unlink()

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Ошибка при обработке Excel файла: {str(e)}",
        )


@api.post("/excel/read-row")
async def read_excel_row(
    file: UploadFile = File(...), row_number: int = 2, columns: list[int] | None = None
):
    """
    Прочитать одну строку из Excel файла и вернуть форматированный текст

    Args:
        file: Загруженный Excel файл
        row_number: Номер строки для чтения (по умолчанию 2 - первая после заголовка)
        columns: Список номеров столбцов [2, 3, 4] (если None, используются столбцы 2, 3, 4)

    Returns:
        Форматированный текст с данными для промта
    """
    try:
        if columns is None:
            columns = [2, 3, 4]  # По умолчанию: Условие, Категория, Параграф

        # Сохраняем файл во временную директорию
        with tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx") as tmp_file:
            contents = await file.read()
            tmp_file.write(contents)
            tmp_path = tmp_file.name

        try:
            # Читаем строку из Excel
            row_text = await read_excel_row_as_text(
                file_path=tmp_path, row_number=row_number, columns=columns
            )

            return {
                "success": True,
                "row_number": row_number,
                "columns": columns,
                "data": row_text,
            }
        finally:
            # Удаляем временный файл
            if Path(tmp_path).exists():
                Path(tmp_path).unlink()

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Ошибка при чтении Excel файла: {str(e)}",
        )


@api.post("/excel/upload-and-process")
async def upload_excel_and_process(
    file: UploadFile = File(...),
    row_number: int = 2,
    prompt_id: int = None,
    model: str = "openai/gpt-4",
    db: Session = Depends(get_db),
):
    """
    Загрузить Excel файл, прочитать строку и отправить на обработку ИИ

    Args:
        file: Загруженный Excel файл
        row_number: Номер строки для обработки
        prompt_id: ID промпта (если нужно переопределить содержимое)
        model: Модель ИИ для обработки

    Returns:
        Результат обработки ИИ
    """
    try:
        # Сохраняем файл во временную директорию
        with tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx") as tmp_file:
            contents = await file.read()
            tmp_file.write(contents)
            tmp_path = tmp_file.name

        try:
            # Читаем данные из Excel (столбцы Условие, Категория, Параграф)
            excel_data = await read_excel_row_as_text(
                file_path=tmp_path, row_number=row_number, columns=[2, 3, 4]
            )

            if not excel_data:
                raise Exception("Не удалось прочитать данные из Excel")

            # Если задан prompt_id, получаем промпт из БД
            if prompt_id:
                prompt = PromptCRUD.get_by_id(db, prompt_id)
                if not prompt:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail=f"Промпт с ID {prompt_id} не найден",
                    )
                prompt_text = prompt.content
            else:
                # Используем данные из Excel как промпт
                prompt_text = f"Решите задачу:\n\n{excel_data}"

            # Вызываем модель ИИ
            ai_response = call_ai_model(
                pdf_path="",  # Для Excel обработки PDF не требуется
                prompt_text=prompt_text,
                model=model,
            )

            if not ai_response:
                raise Exception("ИИ не вернул ответ")

            # Генерируем имя файла для результата
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            result_filename = f"excel_result_{row_number}_{timestamp}.pdf"
            result_path = RESULTS_DIR / result_filename

            # Создаем PDF из ответа ИИ
            pdf_created = create_pdf_from_text(
                text=ai_response,
                output_path=str(result_path),
                title=f"Результат обработки задачи (строка {row_number})",
            )

            if not pdf_created:
                raise Exception("Не удалось создать PDF файл")

            # Формируем URL для доступа к PDF
            result_url = f"/results_pdf/{result_filename}"

            return {
                "success": True,
                "row_number": row_number,
                "excel_data": excel_data,
                "ai_response": ai_response,
                "result_pdf_url": result_url,
                "result_pdf_path": str(result_path),
            }

        finally:
            # Удаляем временный файл
            if Path(tmp_path).exists():
                Path(tmp_path).unlink()

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка при обработке: {str(e)}",
        )


# ========== Новый эндпоинт для прямого запроса к OpenRouter API ==========


@api.post("/ai/process-excel-direct")
async def process_excel_direct_api(
    file: UploadFile = File(...),
    prompt_text: str = "",
    excel_row_number: int = 2,
    pdf_format: int = 1,
    col_2: bool = True,
    col_3: bool = True,
    col_4: bool = True,
    model: str = "anthropic/claude-sonnet-4.5",
    api_key: str = "",
    db: Session = Depends(get_db),
):
    """
    Обработать Excel данные прямым запросом к OpenRouter API

    Args:
        file: Загруженный Excel файл с данными задач
        prompt_text: Текст промпта (может быть пустым, будет использоваться только Excel данные)
        excel_row_number: Номер строки в Excel для извлечения данных (по умолчанию 2)
        pdf_format: Формат генерации PDF (1 - текстовый/reportlab, 2 - LaTeX/xelatex)
        col_2: Включить столбец 2 (Условие) - true/false
        col_3: Включить столбец 3 (Категория) - true/false
        col_4: Включить столбец 4 (Параграф) - true/false
        model: Модель ИИ (например, "anthropic/claude-sonnet-4.5")
        api_key: API ключ для OpenRouter (берется из переменной окружения OPENROUTER_API_KEY если не указан)

    Returns:
        Результат обработки с ссылкой на PDF
    """
    try:
        # Проверяем API ключ
        if not api_key:
            api_key = os.getenv("OPENROUTER_API_KEY", "")
            if not api_key:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="API ключ не предоставлен и не найден в переменной окружения OPENROUTER_API_KEY",
                )

        # Проверяем корректность формата PDF
        if pdf_format not in [1, 2]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="pdf_format должен быть 1 (текстовый) или 2 (LaTeX)",
            )

        # Строим список столбцов на основе переданных флагов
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

        # Сохраняем файл во временную директорию
        with tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx") as tmp_file:
            contents = await file.read()
            tmp_file.write(contents)
            tmp_path = tmp_file.name

        try:
            # Читаем данные задачи из Excel
            excel_data = await read_excel_row_as_text(
                file_path=tmp_path, row_number=excel_row_number, columns=excel_columns
            )

            if not excel_data:
                raise Exception("Не удалось прочитать данные из Excel")

            # Формируем финальный промпт
            if prompt_text.strip():
                # Если промпт указан, объединяем его с данными Excel
                final_prompt = f"{prompt_text}\n\n=== Данные задачи (строка {excel_row_number}) ===\n{excel_data}"
            else:
                # Если промпта нет, используем только Excel данные
                final_prompt = f"Решите следующую задачу:\n\n{excel_data}"

            # Отправляем запрос к OpenRouter API
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            }

            payload = {
                "model": model,
                "messages": [{"role": "user", "content": final_prompt}],
            }

            print(f"📤 Модель: {model}")
            print(f"📝 Промпт (первые 200 символов): {final_prompt[:200]}...")

            response = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers=headers,
                json=payload,
                timeout=60,
            )

            if response.status_code != 200:
                error_detail = response.text
                print(f"❌ Ошибка OpenRouter API: {response.status_code}")
                print(f"📋 Ответ: {error_detail}")
                raise Exception(
                    f"OpenRouter API ошибка {response.status_code}: {error_detail}"
                )

            response_data = response.json()

            # Проверяем наличие ошибки в ответе
            if "error" in response_data:
                error_msg = response_data.get("error", {}).get(
                    "message", "Неизвестная ошибка"
                )
                raise Exception(f"OpenRouter API вернул ошибку: {error_msg}")

            # Извлекаем текст ответа
            if "choices" not in response_data or len(response_data["choices"]) == 0:
                raise Exception("OpenRouter API вернул пустой ответ (нет choices)")

            ai_response = response_data["choices"][0]["message"]["content"]

            if not ai_response:
                raise Exception("ИИ вернул пустой ответ")

            print(f"✅ Получен ответ от ИИ ({len(ai_response)} символов)")

            # Генерируем имя файла для результата
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            format_name = "latex" if pdf_format == 2 else "txt"
            result_filename = (
                f"ai_direct_{excel_row_number}_{format_name}_{timestamp}.pdf"
            )
            result_path = RESULTS_DIR / result_filename

            # Создаем PDF в выбранном формате
            print(f"🔧 Генерируем PDF в формате {format_name}...")
            pdf_created = generate_pdf_by_format(
                text=ai_response,
                output_path=str(result_path),
                title=f"Результат обработки (строка {excel_row_number})",
                format_type=pdf_format,
            )

            if not pdf_created:
                raise Exception("Не удалось создать PDF файл")

            # Формируем URL для доступа к PDF
            result_url = f"/results_pdf/{result_filename}"

            return {
                "success": True,
                "model": model,
                "row_number": excel_row_number,
                "columns": excel_columns,
                "pdf_format": pdf_format,
                "pdf_format_name": "LaTeX (xelatex)"
                if pdf_format == 2
                else "Текстовый (reportlab)",
                "excel_data": excel_data,
                "ai_response": ai_response,
                "result_pdf_url": result_url,
                "result_pdf_path": str(result_path),
                "status": "success",
            }

        finally:
            # Удаляем временный файл
            if Path(tmp_path).exists():
                Path(tmp_path).unlink()

    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Ошибка: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка при обработке: {str(e)}",
        )


# ========== Эндпоинт для инициализации базы данных ==========


@api.post("/init-db", status_code=status.HTTP_200_OK)
def initialize_database():
    """
    Инициализирует базу данных - создает все необходимые таблицы

    Этот эндпоинт можно вызвать после запуска контейнера для быстрой инициализации БД
    без перезагрузки сервера.

    Returns:
        Информацию об успешной инициализации
    """
    try:
        print("🔧 Инициализация базы данных...")
        init_db()
        print("✅ База данных успешно инициализирована")

        return {
            "success": True,
            "message": "База данных успешно инициализирована",
            "status": "Database initialized successfully",
        }
    except Exception as e:
        print(f"❌ Ошибка при инициализации БД: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка при инициализации базы данных: {str(e)}",
        )
