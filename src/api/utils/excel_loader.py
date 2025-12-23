"""
Утилиты для загрузки и обработки Excel файлов проектов
"""

from pathlib import Path

import pandas as pd


class ExcelLoader:
    """Класс для загрузки и валидации Excel файлов"""

    def __init__(self, excel_path: str):
        """
        Инициализация загрузчика Excel

        Args:
            excel_path: Путь к master.xlsx файлу
        """
        self.excel_path = Path(excel_path)
        self.excel_file = None
        self.df_tasks = None
        self.df_theory = None
        self.df_template = None
        self.df_settings = None

    def load(self) -> bool:
        """
        Загрузить Excel файл и все листы

        Returns:
            True если успешно, False если ошибка
        """
        try:
            if not self.excel_path.exists():
                print(f"❌ Файл не найден: {self.excel_path}")
                return False

            # Загружаем листы
            self.df_tasks = pd.read_excel(self.excel_path, sheet_name="Задачи")
            self.df_theory = pd.read_excel(self.excel_path, sheet_name="Теория")
            self.df_template = pd.read_excel(self.excel_path, sheet_name="Шаблон_LaTeX")
            self.df_settings = pd.read_excel(self.excel_path, sheet_name="Настройки")

            print(f"✅ Excel загружен: {self.excel_path.name}")
            print(f"   - Задачи: {len(self.df_tasks)} строк")
            print(f"   - Теория: {len(self.df_theory)} строк")
            return True

        except Exception as e:
            print(f"❌ Ошибка загрузки Excel: {e}")
            return False

    def validate(self) -> tuple[bool, list[str]]:
        """
        Валидировать структуру Excel файла

        Returns:
            Кортеж (успех: bool, список ошибок: List[str])
        """
        errors = []

        # Проверяем листы
        required_sheets = ["Задачи", "Теория", "Шаблон_LaTeX", "Настройки"]
        try:
            xls = pd.ExcelFile(self.excel_path)
            for sheet in required_sheets:
                if sheet not in xls.sheet_names:
                    errors.append(f"Отсутствует лист: {sheet}")
        except Exception as e:
            errors.append(f"Ошибка чтения Excel: {e}")
            return False, errors

        # Проверяем столбцы в листе "Задачи"
        required_task_columns = [
            "task_id",
            "Номер",
            "ID_batch",
            "Раздел",
            "Параграф",
            "Категория",
            "Сложность",
            "Тип",
            "Условие",
            "Ответ",
            "Рисунок",
            "Страница",
            "PNG_страница",
            "PNG_условие",
            "PNG_конкурент",
            "Статус",
            "Confidence",
            "Комментарий",
        ]
        if self.df_tasks is not None:
            for col in required_task_columns:
                if col not in self.df_tasks.columns:
                    errors.append(f"Отсутствует столбец в листе Задачи: {col}")

        # Проверяем столбцы в листе "Теория"
        required_theory_columns = [
            "ID_batch",
            "Название",
            "Страница_от",
            "Страница_до",
            "Кол_во",
            "Теория",
            "Статус",
        ]
        if self.df_theory is not None:
            for col in required_theory_columns:
                if col not in self.df_theory.columns:
                    errors.append(f"Отсутствует столбец в листе Теория: {col}")

        # Проверяем совпадение ID_batch
        if self.df_tasks is not None and self.df_theory is not None:
            task_batches = set(self.df_tasks["ID_batch"].dropna().unique())
            theory_batches = set(self.df_theory["ID_batch"].dropna().unique())
            missing_in_theory = task_batches - theory_batches
            if missing_in_theory:
                errors.append(f"В листе Теория отсутствуют батчи: {missing_in_theory}")

        success = len(errors) == 0
        return success, errors

    def get_tasks_for_batch(self, batch_id: str) -> list[dict]:
        """
        Получить все задачи конкретного batch'а

        Args:
            batch_id: ID batch (Гл.I §1)

        Returns:
            Список словарей с задачами
        """
        if self.df_tasks is None:
            return []

        batch_tasks = self.df_tasks[self.df_tasks["ID_batch"] == batch_id]
        return batch_tasks.to_dict("records")

    def get_theory(self, batch_id: str) -> dict | None:
        """
        Получить информацию о теории batch'а

        Args:
            batch_id: ID batch

        Returns:
            Словарь с информацией о теории или None
        """
        if self.df_theory is None:
            return None

        theory = self.df_theory[self.df_theory["ID_batch"] == batch_id]
        if len(theory) > 0:
            return theory.iloc[0].to_dict()
        return None

    def get_previous_batches(self, batch_id: str) -> list[str]:
        """
        Получить список всех батчей, которые идут ДО текущего

        Args:
            batch_id: ID текущего batch

        Returns:
            Список ID предыдущих батчей
        """
        if self.df_theory is None:
            return []

        all_batches = self.df_theory["ID_batch"].dropna().unique()
        try:
            current_idx = list(all_batches).index(batch_id)
            return list(all_batches[:current_idx])
        except (ValueError, IndexError):
            return []

    def get_all_batches(self) -> list[str]:
        """
        Получить список всех батчей в проекте

        Returns:
            Список ID батчей
        """
        if self.df_theory is None:
            return []
        return self.df_theory["ID_batch"].dropna().unique().tolist()

    def get_theory_text(self, batch_id: str) -> str:
        """
        Получить текст теории для batch'а

        Args:
            batch_id: ID batch

        Returns:
            Текст теории
        """
        theory = self.get_theory(batch_id)
        if not theory or "Теория" not in theory:
            return ""
        return str(theory.get("Теория", ""))

    def get_statistics(self) -> dict:
        """
        Получить статистику по Excel файлу

        Returns:
            Словарь со статистикой
        """
        return {
            "total_tasks": len(self.df_tasks) if self.df_tasks is not None else 0,
            "total_batches": len(self.df_theory) if self.df_theory is not None else 0,
            "task_columns": len(self.df_tasks.columns)
            if self.df_tasks is not None
            else 0,
            "theory_columns": len(self.df_theory.columns)
            if self.df_theory is not None
            else 0,
        }
