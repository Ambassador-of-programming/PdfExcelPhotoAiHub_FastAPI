import base64
import os

import requests
from dotenv import load_dotenv

load_dotenv()

# URL для OpenRouter API
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
# API ключ из переменных окружения или дефолтный
API_KEY = os.getenv(
    "OPENROUTER_API_KEY",
    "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",
)


def encode_pdf_to_base64(pdf_path: str) -> str:
    """Кодирует PDF файл в base64"""
    with open(pdf_path, "rb") as pdf_file:
        return base64.b64encode(pdf_file.read()).decode("utf-8")


def call_ai_model(
    pdf_path: str, prompt_text: str, model: str = "openai/gpt-5.1"
) -> str | None:
    """
    Вызывает модель ИИ через OpenRouter API

    Args:
        pdf_path: Путь к PDF файлу
        prompt_text: Текст промпта
        model: Название модели ИИ

    Returns:
        Ответ от ИИ или None в случае ошибки
    """
    try:
        # Кодируем PDF в base64
        base64_pdf = encode_pdf_to_base64(pdf_path)
        data_url = f"data:application/pdf;base64,{base64_pdf}"

        # Формируем сообщения для API
        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt_text},
                    {
                        "type": "file",
                        "file": {"filename": "document.pdf", "file_data": data_url},
                    },
                ],
            }
        ]

        # Настройка плагина для парсинга PDF
        plugins = [
            {
                "id": "file-parser",
                "pdf": {
                    "engine": "mistral-ocr"  # Движок для OCR
                },
            }
        ]

        # Формируем payload
        payload = {"model": model, "messages": messages, "plugins": plugins}

        # Заголовки для запроса
        headers = {
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
        }

        # Отправляем запрос
        response = requests.post(
            OPENROUTER_URL, headers=headers, json=payload, timeout=300
        )
        response.raise_for_status()

        # Получаем ответ
        result = response.json()

        # Извлекаем текст ответа
        if "choices" in result and len(result["choices"]) > 0:
            answer = result["choices"][0]["message"]["content"]
            return answer
        else:
            return None

    except requests.exceptions.RequestException as e:
        raise Exception(f"Ошибка при запросе к API: {str(e)}")
    except Exception as e:
        raise Exception(f"Неожиданная ошибка: {str(e)}")
