import os
import shutil
import tempfile

import anthropic
from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status

from src.api.utils.claude_helpers import send_request_with_images
from src.api.utils.image_helpers import get_supported_formats, is_valid_image_file

cloude_api = APIRouter()


@cloude_api.post("/photos_cloude_text", status_code=status.HTTP_200_OK)
async def photos_cloude_text(
    api_key: str = Form(...),
    prompt: str = Form(...),
    files: list[UploadFile] = File(...),
):
    """
    Анализирует загруженные фотографии с помощью Claude AI модели.

    Args:
        api_key: API ключ для Anthropic
        prompt: Промпт для AI модели
        files: Одно или несколько изображений

    Returns:
        JSON с текстовым анализом от AI модели
    """

    if not files:
        raise HTTPException(
            status_code=400, detail="Необходимо загрузить хотя бы одно изображение"
        )

    if not prompt:
        raise HTTPException(status_code=400, detail="Необходимо предоставить промпт")

    if not api_key:
        raise HTTPException(status_code=400, detail="Необходимо предоставить API ключ")

    # Создаем временную директорию для сохранения файлов
    temp_dir = tempfile.mkdtemp()
    image_paths = []

    try:
        # Сохраняем загруженные файлы
        for file in files:
            if not file.filename:
                continue

            # Проверяем расширение файла
            if not is_valid_image_file(file.filename):
                supported = ", ".join(get_supported_formats())
                raise HTTPException(
                    status_code=400,
                    detail=f"Неподдерживаемый формат файла: {file.filename}. Используйте {supported}.",
                )

            # Сохраняем файл
            file_path = os.path.join(temp_dir, file.filename)
            with open(file_path, "wb") as buffer:
                content = await file.read()
                buffer.write(content)

            image_paths.append(file_path)

        if not image_paths:
            raise HTTPException(
                status_code=400, detail="Не удалось сохранить ни один файл"
            )

        # Отправляем запрос в Claude API
        response_text = send_request_with_images(api_key, prompt, image_paths)

        return {
            "status": "success",
            "prompt": prompt,
            "files_count": len(image_paths),
            "response": response_text,
        }

    except anthropic.APIError as e:
        raise HTTPException(status_code=400, detail=f"Ошибка API Anthropic: {str(e)}")

    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Ошибка при обработке изображений: {str(e)}"
        )

    finally:
        # Удаляем временную директорию
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)
