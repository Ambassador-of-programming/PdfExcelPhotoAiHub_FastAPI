"""
Утилиты для сбора изображений (страницы учебника и решения конкурента)
"""

import base64
from pathlib import Path


class ImageCollector:
    """Класс для сбора изображений для API запроса"""

    def __init__(
        self,
        project_path: str,
        textbook_dir: str = "textbook",
        competitor_dir: str = "competitor",
    ):
        """
        Инициализация сборщика изображений

        Args:
            project_path: Путь к корневой папке проекта
            textbook_dir: Название папки с страницами учебника
            competitor_dir: Название папки с решениями конкурента
        """
        self.project_path = Path(project_path)
        self.textbook_path = self.project_path / textbook_dir
        self.competitor_path = self.project_path / competitor_dir

    def collect_for_batch(self, tasks: list[dict]) -> list[dict]:
        """
        Собрать все изображения для batch'а задач

        Args:
            tasks: Список задач с информацией о страницах и решениях

        Returns:
            Список словарей с изображениями (base64 + метаданные)
        """
        images = []

        # === 1. Собираем страницы учебника ===
        pages_added = set()
        for task in tasks:
            pages = str(task.get("Страница", "")).split(",")
            for page in pages:
                page = page.strip()
                if page and page not in pages_added and page.isdigit():
                    png_path = self.textbook_path / f"{int(page):03d}.png"
                    if png_path.exists():
                        try:
                            image_data = self._encode_image(png_path)
                            images.append(
                                {
                                    "type": "textbook_page",
                                    "page": page,
                                    "path": str(png_path),
                                    "data": image_data,
                                    "media_type": "image/png",
                                }
                            )
                            pages_added.add(page)
                            print(f"✅ Добавлена страница {page}")
                        except Exception as e:
                            print(f"⚠️ Ошибка при загрузке страницы {page}: {e}")
                    else:
                        print(f"⚠️ Страница не найдена: {png_path}")

        # === 2. Собираем решения конкурента ===
        competitor_added = set()
        for task in tasks:
            competitor_file = task.get("PNG_конкурент")
            if (
                competitor_file
                and str(competitor_file).strip() != ""
                and str(competitor_file).lower() != "nan"
            ):
                competitor_file = str(competitor_file).strip()
                if competitor_file not in competitor_added:
                    full_path = self.project_path / competitor_file
                    if full_path.exists():
                        try:
                            image_data = self._encode_image(full_path)
                            media_type = (
                                "image/jpeg"
                                if full_path.suffix.lower() in [".jpg", ".jpeg"]
                                else "image/png"
                            )
                            images.append(
                                {
                                    "type": "competitor_solution",
                                    "task_num": str(task.get("Номер", "unknown")),
                                    "path": str(full_path),
                                    "data": image_data,
                                    "media_type": media_type,
                                }
                            )
                            competitor_added.add(competitor_file)
                            print(
                                f"✅ Добавлено решение конкурента для задачи {task.get('Номер')}"
                            )
                        except Exception as e:
                            print(
                                f"⚠️ Ошибка при загрузке решения конкурента {competitor_file}: {e}"
                            )
                    else:
                        print(f"⚠️ Файл решения не найден: {full_path}")

        print(
            f"\n📊 Собрано изображений: {len(images)} (страниц: {len(pages_added)}, решений: {len(competitor_added)})"
        )
        return images

    def validate_textbook_pages(self, tasks: list[dict]) -> dict[str, list]:
        """
        Проверить наличие всех требуемых страниц учебника

        Args:
            tasks: Список задач

        Returns:
            Словарь с найденными и отсутствующими страницами
        """
        found = []
        missing = []

        pages_needed = set()
        for task in tasks:
            pages = str(task.get("Страница", "")).split(",")
            for page in pages:
                page = page.strip()
                if page and page.isdigit():
                    pages_needed.add(int(page))

        for page in sorted(pages_needed):
            png_path = self.textbook_path / f"{page:03d}.png"
            if png_path.exists():
                found.append(page)
            else:
                missing.append(page)

        return {
            "found": found,
            "missing": missing,
            "total_needed": len(pages_needed),
            "total_found": len(found),
        }

    def validate_competitor_solutions(self, tasks: list[dict]) -> dict[str, list]:
        """
        Проверить наличие решений конкурента

        Args:
            tasks: Список задач

        Returns:
            Словарь с найденными и отсутствующими решениями
        """
        found = []
        missing = []

        for task in tasks:
            competitor_file = task.get("PNG_конкурент")
            if (
                competitor_file
                and str(competitor_file).strip() != ""
                and str(competitor_file).lower() != "nan"
            ):
                full_path = self.project_path / str(competitor_file).strip()
                if full_path.exists():
                    found.append(str(competitor_file))
                else:
                    missing.append(str(competitor_file))

        return {
            "found": found,
            "missing": missing,
            "total_found": len(found),
            "total_missing": len(missing),
        }

    @staticmethod
    def _encode_image(image_path: Path) -> str:
        """
        Кодировать изображение в base64

        Args:
            image_path: Путь к изображению

        Returns:
            Base64 строка
        """
        with open(image_path, "rb") as image_file:
            return base64.standard_b64encode(image_file.read()).decode("utf-8")

    def get_textbook_dir(self) -> Path:
        """Получить путь к папке учебника"""
        return self.textbook_path

    def get_competitor_dir(self) -> Path:
        """Получить путь к папке решений конкурента"""
        return self.competitor_path
