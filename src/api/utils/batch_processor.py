"""
Утилиты для обработки batch'ей задач
"""

import re


class BatchProcessor:
    """Класс для обработки batch'ей с Claude API"""

    def __init__(self, claude_api_key: str, model: str = "claude-sonnet-4-20250514"):
        """
        Инициализация процессора batch'ей

        Args:
            claude_api_key: API ключ Anthropic
            model: Модель Claude
        """
        self.api_key = claude_api_key
        self.model = model

    def build_batch_prompt(
        self,
        batch_title: str,
        theory_text: str,
        previous_topics: list[str],
        tasks: list[dict],
        images_count: int = 0,
    ) -> str:
        """
        Построить промпт для обработки batch'а

        Args:
            batch_title: Название batch'а (параграфа)
            theory_text: Текст теории
            previous_topics: Список пройденных тем
            tasks: Список задач
            images_count: Количество прикреплённых изображений

        Returns:
            Полный текст промпта
        """
        prompt_parts = []

        # === ПРОЙДЕННЫЕ ТЕМЫ ===
        if previous_topics:
            prompt_parts.append("=== ПРОЙДЕННЫЕ ТЕМЫ ===")
            for i, topic in enumerate(previous_topics, 1):
                prompt_parts.append(f"{i}. {topic}")
            prompt_parts.append("")

        # === ТЕКУЩАЯ ТЕМА ===
        prompt_parts.append("=== ТЕКУЩАЯ ТЕМА ===")
        prompt_parts.append(batch_title)
        prompt_parts.append("")

        # === ТЕОРИЯ ===
        if theory_text:
            prompt_parts.append("=== ТЕОРИЯ ===")
            prompt_parts.append(theory_text)
            prompt_parts.append("")

        # === ЗАДАЧИ ===
        prompt_parts.append("=== ЗАДАЧИ ДЛЯ РЕШЕНИЯ ===")
        for task in tasks:
            task_num = task.get("Номер", "unknown")
            condition = task.get("Условие", "")
            prompt_parts.append(f"№{task_num}: {condition}")
        prompt_parts.append("")

        # === ПРИКРЕПЛЁННЫЕ ИЗОБРАЖЕНИЯ ===
        if images_count > 0:
            prompt_parts.append("=== ПРИКРЕПЛЁННЫЕ ИЗОБРАЖЕНИЯ ===")
            prompt_parts.append(f"Всего прикреплено изображений: {images_count}")
            prompt_parts.append(
                "(Страницы учебника и решения конкурента приложены ниже)"
            )
            prompt_parts.append("")

        # === ИНСТРУКЦИЯ ===
        prompt_parts.append("=== ИНСТРУКЦИЯ ===")
        prompt_parts.append("Реши ВСЕ задачи из списка выше.")
        prompt_parts.append("Для каждой задачи выдай решение в формате LaTeX.")
        prompt_parts.append(
            "Если приложены решения конкурента — используй их как РЕФЕРЕНС для проверки,"
        )
        prompt_parts.append("но создавай более подробные и понятные объяснения.")
        prompt_parts.append("НЕ копируй решения конкурента дословно.")
        prompt_parts.append("")
        prompt_parts.append("Формат вывода:")
        prompt_parts.append("%% ЗАДАЧА 1 %%")
        prompt_parts.append("...решение...")
        prompt_parts.append("")
        prompt_parts.append("%% ЗАДАЧА 2 %%")
        prompt_parts.append("...решение...")

        return "\n".join(prompt_parts)

    def parse_response(self, response: str) -> dict[str, str]:
        """
        Парсить ответ от Claude и разбить на отдельные решения

        Args:
            response: Полный ответ от Claude

        Returns:
            Словарь {номер_задачи: решение}
        """
        solutions = {}

        # Ищем блоки вида "%% ЗАДАЧА 1 %%" и "%% ЗАДАЧА 2 %%" и т.д.
        pattern = r"%%\s*ЗАДАЧА\s*([^%]+)\s*%%\s*(.*?)(?=%%\s*ЗАДАЧА|$)"
        matches = re.finditer(pattern, response, re.DOTALL | re.IGNORECASE)

        for match in matches:
            task_num = match.group(1).strip()
            solution = match.group(2).strip()

            if task_num and solution:
                solutions[task_num] = solution

        return solutions

    def extract_system_prompt(self) -> str:
        """
        Получить системный промпт для Claude

        Returns:
            Системный промпт
        """
        return """Ты — опытный репетитор по точным наукам (геометрия, математика).

Твоя задача — создавать подробные, понятные решения школьных задач.

Требования:
1. Записывать "Дано" и "Найти/Доказать"
2. Делать чертёж (TikZ код, если нужен)
3. Пошаговое решение с объяснениями каждого шага
4. Ссылки на теоремы и свойства
5. Чёткий ответ в конце

Если приложены решения конкурента — используй их как РЕФЕРЕНС,
но создавай СВОЁ решение (более подробное и понятное).
НЕ копируй решения конкурента дословно.

Формат вывода — LaTeX."""

    def validate_batch(self, tasks: list[dict]) -> tuple[bool, list[str]]:
        """
        Валидировать batch перед отправкой

        Args:
            tasks: Список задач

        Returns:
            Кортеж (успех: bool, список ошибок: List[str])
        """
        errors = []

        if not tasks:
            errors.append("Batch не содержит задач")
            return False, errors

        for task in tasks:
            if not task.get("Номер"):
                errors.append(f"Задача без номера: {task}")
            if not task.get("Условие"):
                errors.append(f"Задача {task.get('Номер', 'unknown')} без условия")

        return len(errors) == 0, errors

    def estimate_cost(self, tasks: list[dict], images_count: int = 0) -> dict:
        """
        Оценить стоимость обработки batch'а

        Args:
            tasks: Список задач
            images_count: Количество изображений

        Returns:
            Словарь со смета по токенам
        """
        # Примерная оценка по токенам
        system_tokens = 500
        theory_tokens = 300  # В среднем
        conditions_tokens = len(tasks) * 100  # По ~100 токен на задачу
        images_tokens = images_count * 300  # По ~300 токен на изображение
        response_tokens = 100 * len(tasks)  # По ~100 токен на решение

        input_tokens = system_tokens + theory_tokens + conditions_tokens + images_tokens
        output_tokens = response_tokens

        # Стоимость Claude Sonnet 4 (примерная)
        input_cost = (input_tokens / 1000) * 0.003  # $0.003 за 1K входящих токенов
        output_cost = (output_tokens / 1000) * 0.015  # $0.015 за 1K исходящих токенов

        return {
            "estimated_input_tokens": input_tokens,
            "estimated_output_tokens": output_tokens,
            "estimated_total_tokens": input_tokens + output_tokens,
            "estimated_input_cost": round(input_cost, 4),
            "estimated_output_cost": round(output_cost, 4),
            "estimated_total_cost": round(input_cost + output_cost, 4),
            "currency": "USD",
        }
