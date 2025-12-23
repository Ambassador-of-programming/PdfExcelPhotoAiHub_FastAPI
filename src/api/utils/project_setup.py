"""
Утилиты для инициализации и управления структурой проекта
"""

import os
import shutil
from datetime import datetime
from pathlib import Path


class ProjectSetupManager:
    """Менеджер для создания и управления структурой проекта"""

    def __init__(self, base_path: str = "projects"):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)

    def create_project_structure(self, project_name: str) -> dict[str, str]:
        """
        Создать структуру папок для проекта

        Args:
            project_name: Название проекта на латинице (например: geo7a, math6v)

        Returns:
            Dict с путями к созданным папкам
        """
        # Создаём главную папку проекта
        project_dir = self.base_path / project_name
        project_dir.mkdir(parents=True, exist_ok=True)

        # Создаём подпапки
        folders = {
            "project_dir": project_dir.as_posix(),
            "textbook_dir": (project_dir / "textbook").as_posix(),
            "competitor_dir": (project_dir / "competitor").as_posix(),
            "output_dir": (project_dir / "output").as_posix(),
            "excel_dir": (project_dir / "excel").as_posix(),
            "logs_dir": (project_dir / "logs").as_posix(),
        }

        # Создаём все папки
        for folder_path in folders.values():
            Path(folder_path).mkdir(parents=True, exist_ok=True)

        return folders

    def get_project_paths(self, project_name: str) -> dict[str, str] | None:
        """
        Получить пути проекта (если он существует)

        Args:
            project_name: Название проекта

        Returns:
            Dict с путями или None если проекта нет
        """
        project_dir = self.base_path / project_name

        if not project_dir.exists():
            return None

        return {
            "project_dir": project_dir.as_posix(),
            "textbook_dir": (project_dir / "textbook").as_posix(),
            "competitor_dir": (project_dir / "competitor").as_posix(),
            "output_dir": (project_dir / "output").as_posix(),
            "excel_dir": (project_dir / "excel").as_posix(),
            "logs_dir": (project_dir / "logs").as_posix(),
        }

    def save_excel_file(
        self, project_name: str, file_content: bytes, filename: str
    ) -> str:
        """
        Сохранить Excel файл в папку проекта

        Args:
            project_name: Название проекта
            file_content: Содержимое файла (bytes)
            filename: Название файла

        Returns:
            Путь к сохранённому файлу
        """
        # Проверяем что проект существует
        project_dir = self.base_path / project_name
        excel_dir = project_dir / "excel"

        if not excel_dir.exists():
            raise ValueError(
                f"Проект '{project_name}' не инициализирован. Сначала создайте структуру проекта."
            )

        # Сохраняем файл
        file_path = excel_dir / filename
        with open(file_path, "wb") as f:
            f.write(file_content)

        return file_path.as_posix()

    def get_excel_files(self, project_name: str) -> list[dict[str, str]]:
        """
        Получить список Excel файлов проекта

        Args:
            project_name: Название проекта

        Returns:
            Список файлов с информацией
        """
        excel_dir = self.base_path / project_name / "excel"

        if not excel_dir.exists():
            return []

        files = []
        for file_path in excel_dir.glob("*.xlsx"):
            stat = file_path.stat()
            files.append(
                {
                    "filename": file_path.name,
                    "path": file_path.as_posix(),
                    "size": stat.st_size,
                    "created_at": datetime.fromtimestamp(stat.st_ctime).isoformat(),
                    "modified_at": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                }
            )

        # Сортируем по времени изменения (новые сверху)
        files.sort(key=lambda x: x["modified_at"], reverse=True)

        return files

    def delete_excel_file(self, project_name: str, filename: str) -> bool:
        """
        Удалить Excel файл

        Args:
            project_name: Название проекта
            filename: Название файла

        Returns:
            True если удалено, False если файла не было
        """
        file_path = self.base_path / project_name / "excel" / filename

        if not file_path.exists():
            return False

        file_path.unlink()
        return True

    def delete_project(self, project_name: str) -> bool:
        """
        Удалить весь проект (со всеми папками и файлами)

        Args:
            project_name: Название проекта

        Returns:
            True если удалено, False если проекта не было
        """
        project_dir = self.base_path / project_name

        if not project_dir.exists():
            return False

        shutil.rmtree(project_dir)
        return True

    def get_project_size(self, project_name: str) -> int:
        """
        Получить размер всех файлов проекта в байтах

        Args:
            project_name: Название проекта

        Returns:
            Размер в байтах
        """
        project_dir = self.base_path / project_name

        if not project_dir.exists():
            return 0

        total_size = 0
        for dirpath, dirnames, filenames in os.walk(project_dir):
            for filename in filenames:
                filepath = os.path.join(dirpath, filename)
                if os.path.exists(filepath):
                    total_size += os.path.getsize(filepath)

        return total_size

    def get_directory_stats(self, project_name: str) -> dict:
        """
        Получить статистику по папкам проекта

        Args:
            project_name: Название проекта

        Returns:
            Dict со статистикой
        """
        paths = self.get_project_paths(project_name)

        if not paths:
            return None

        stats = {}
        for folder_name, folder_path in paths.items():
            folder = Path(folder_path)
            if folder.exists():
                files = list(folder.glob("*"))
                file_count = len([f for f in files if f.is_file()])
                dir_count = len([f for f in files if f.is_dir()])

                stats[folder_name] = {
                    "path": folder.as_posix(),
                    "files": file_count,
                    "directories": dir_count,
                    "exists": True,
                }
            else:
                stats[folder_name] = {
                    "path": folder.as_posix(),
                    "files": 0,
                    "directories": 0,
                    "exists": False,
                }

        return stats


# Экземпляр по умолчанию
project_setup = ProjectSetupManager()
