"""
Вспомогательные функции для работы с Claude API от Anthropic
"""

import anthropic


def send_request_with_images(api_key: str, prompt: str, image_paths: list[str]) -> str:
    """
    Отправляет запрос в Claude API с изображениями

    Args:
        api_key: API ключ Anthropic
        prompt: Текстовый промпт
        image_paths: Список путей к изображениям

    Returns:
        Текст ответа от AI модели Claude

    Raises:
        anthropic.APIError: Если возникла ошибка при работе с API
    """
    from .image_helpers import encode_image, get_media_type

    # Инициализируем клиент с переданным API ключом
    client = anthropic.Anthropic(api_key=api_key)

    # Формируем массив content
    content = []

    # Добавляем все изображения
    for image_path in image_paths:
        image_data = encode_image(image_path)
        media_type = get_media_type(image_path)

        content.append(
            {
                "type": "image",
                "source": {
                    "type": "base64",
                    "media_type": media_type,
                    "data": image_data,
                },
            }
        )

    # Добавляем текстовый промпт
    content.append({"type": "text", "text": prompt})

    # Отправляем запрос
    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=4096,
        messages=[{"role": "user", "content": content}],
    )

    return message.content[0].text
