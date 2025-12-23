"""
Примеры тестов для API и утилит Andreevich FastAPI

Используйте pytest для запуска:
    pytest tests/
    pytest tests/ --cov=src
    pytest tests/test_api.py::test_create_project -v
"""

import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src.api.crud import (
    ProjectBatchCRUD,
    ProjectCRUD,
    ProjectTaskCRUD,
)
from src.database import Base, get_db

# Импортируем наше приложение
from src.main import app

# ============================================================================
# FIXTURES
# ============================================================================


@pytest.fixture(scope="function")
def test_db():
    """Создаёт временную тестовую БД"""
    # Используем in-memory SQLite для тестов
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)

    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    yield TestingSessionLocal()

    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client(test_db):
    """Создаёт тестовый FastAPI клиент"""
    return TestClient(app)


@pytest.fixture
def sample_project_data():
    """Пример данных проекта"""
    return {
        "name": "test_geo7a",
        "title": "Тестовая геометрия 7",
        "description": "Тестовый проект",
        "subject": "Геометрия",
        "grade": "7",
        "author": "Тестовый автор",
        "excel_path": "/data/test.xlsx",
        "textbook_dir": "/data/textbook",
        "competitor_dir": "/data/competitor",
        "output_dir": "/data/output",
    }


@pytest.fixture
def sample_project(test_db, sample_project_data):
    """Создаёт пример проекта в БД"""
    project = ProjectCRUD.create(test_db, sample_project_data)
    return project


# ============================================================================
# API TESTS
# ============================================================================


class TestProjectAPI:
    """Тесты для Project endpoints"""

    def test_create_project(self, client, sample_project_data):
        """Тест создания проекта"""
        response = client.post("/v1/projects", json=sample_project_data)

        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "test_geo7a"
        assert data["status"] == "pending"
        assert data["total_batches"] == 0

    def test_get_project(self, client, sample_project):
        """Тест получения проекта"""
        response = client.get(f"/v1/projects/{sample_project.id}")

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == sample_project.id
        assert data["name"] == "test_geo7a"

    def test_list_projects(self, client, sample_project):
        """Тест получения списка проектов"""
        response = client.get("/v1/projects")

        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert any(p["id"] == sample_project.id for p in data)

    def test_update_project(self, client, sample_project):
        """Тест обновления проекта"""
        update_data = {
            "title": "Обновлённая геометрия",
            "description": "Обновленный проект",
        }
        response = client.put(f"/v1/projects/{sample_project.id}", json=update_data)

        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Обновлённая геометрия"

    def test_delete_project(self, client, sample_project):
        """Тест удаления проекта"""
        response = client.delete(f"/v1/projects/{sample_project.id}")

        assert response.status_code == 204

    def test_get_project_not_found(self, client):
        """Тест 404 при несуществующем проекте"""
        response = client.get("/v1/projects/99999")

        assert response.status_code == 404


class TestBatchAPI:
    """Тесты для Batch endpoints"""

    def test_get_project_batches(self, client, sample_project, test_db):
        """Тест получения batch'ей проекта"""
        # Создаём batch
        batch_data = {
            "project_id": sample_project.id,
            "batch_id": "Гл.I §1",
            "status": "pending",
        }
        ProjectBatchCRUD.create(test_db, batch_data)

        response = client.get(f"/v1/projects/{sample_project.id}/batches")

        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1

    def test_get_batch_progress(self, client, sample_project, test_db):
        """Тест получения прогресса batch'а"""
        # Создаём batch
        batch_data = {
            "project_id": sample_project.id,
            "batch_id": "Гл.I §1",
            "status": "in_progress",
        }
        batch = ProjectBatchCRUD.create(test_db, batch_data)

        response = client.get(
            f"/v1/projects/{sample_project.id}/batches/{batch.id}/progress"
        )

        assert response.status_code == 200
        data = response.json()
        assert "progress_percentage" in data


class TestTaskAPI:
    """Тесты для Task endpoints"""

    def test_get_project_tasks(self, client, sample_project, test_db):
        """Тест получения задач проекта"""
        # Создаём batch и задачу
        batch_data = {"project_id": sample_project.id, "batch_id": "Гл.I §1"}
        batch = ProjectBatchCRUD.create(test_db, batch_data)

        task_data = {
            "project_id": sample_project.id,
            "batch_id": "Гл.I §1",
            "task_number": "1.1",
            "condition": "Найти...",
            "status": "pending",
        }
        ProjectTaskCRUD.create(test_db, task_data)

        response = client.get(f"/v1/projects/{sample_project.id}/tasks")

        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1

    def test_get_task(self, client, sample_project, test_db):
        """Тест получения конкретной задачи"""
        # Создаём задачу
        task_data = {
            "project_id": sample_project.id,
            "batch_id": "Гл.I §1",
            "task_number": "1.1",
            "condition": "Найти...",
            "status": "pending",
        }
        task = ProjectTaskCRUD.create(test_db, task_data)

        response = client.get(f"/v1/projects/{sample_project.id}/tasks/{task.id}")

        assert response.status_code == 200
        data = response.json()
        assert data["task_number"] == "1.1"


class TestProgressAPI:
    """Тесты для Progress endpoints"""

    def test_get_project_progress(self, client, sample_project, test_db):
        """Тест получения прогресса проекта"""
        response = client.get(f"/v1/projects/{sample_project.id}/progress")

        assert response.status_code == 200
        data = response.json()
        assert "project_id" in data
        assert "total_batches" in data
        assert "completed_batches" in data


# ============================================================================
# UTILITY TESTS
# ============================================================================


class TestExcelLoader:
    """Тесты для ExcelLoader"""

    def test_excel_loader_init(self):
        """Тест инициализации ExcelLoader"""
        from src.api.utils.excel_loader import ExcelLoader

        loader = ExcelLoader("/data/test.xlsx")
        assert loader.excel_path == Path("/data/test.xlsx")

    def test_excel_loader_validate_no_file(self):
        """Тест валидации при отсутствии файла"""
        from src.api.utils.excel_loader import ExcelLoader

        loader = ExcelLoader("/nonexistent/test.xlsx")
        assert not loader.load()


class TestImageCollector:
    """Тесты для ImageCollector"""

    def test_image_collector_init(self):
        """Тест инициализации ImageCollector"""
        from src.api.utils.image_collector import ImageCollector

        collector = ImageCollector(
            project_path="/data", textbook_dir="textbook", competitor_dir="competitor"
        )
        assert collector.project_path == Path("/data")


class TestImageHelpers:
    """Тесты для image_helpers"""

    def test_is_valid_image_file(self):
        """Тест валидации расширения изображения"""
        from src.api.utils.image_helpers import is_valid_image_file

        assert is_valid_image_file("test.png")
        assert is_valid_image_file("test.jpg")
        assert is_valid_image_file("test.jpeg")
        assert not is_valid_image_file("test.txt")
        assert not is_valid_image_file("test.pdf")

    def test_get_media_type(self):
        """Тест определения MIME типа"""
        from src.api.utils.image_helpers import get_media_type

        assert get_media_type("test.png") == "image/png"
        assert get_media_type("test.jpg") == "image/jpeg"
        assert get_media_type("test.jpeg") == "image/jpeg"


class TestBatchProcessor:
    """Тесты для BatchProcessor"""

    def test_batch_processor_init(self):
        """Тест инициализации BatchProcessor"""
        from src.api.utils.batch_processor import BatchProcessor

        processor = BatchProcessor(api_key="test-key")
        assert processor.api_key == "test-key"

    def test_batch_processor_validate_batch(self):
        """Тест валидации batch'а"""
        from src.api.utils.batch_processor import BatchProcessor

        processor = BatchProcessor(api_key="test-key")

        # Валидный batch
        tasks = [
            {"Номер": "1", "Условие": "Найти"},
            {"Номер": "2", "Условие": "Доказать"},
        ]
        is_valid, errors = processor.validate_batch(tasks)
        assert is_valid
        assert len(errors) == 0

        # Невалидный batch (нет Номера)
        invalid_tasks = [
            {"Условие": "Найти"},  # Нет Номера
        ]
        is_valid, errors = processor.validate_batch(invalid_tasks)
        assert not is_valid
        assert len(errors) > 0

    def test_batch_processor_parse_response(self):
        """Тест парсирования ответа Claude"""
        from src.api.utils.batch_processor import BatchProcessor

        processor = BatchProcessor(api_key="test-key")

        # Пример ответа
        response = """
        Решение первых задач:
        
        %% ЗАДАЧА 1 %%
        \\textbf{Решение:} ...первое решение...
        
        %% ЗАДАЧА 2 %%
        \\textbf{Решение:} ...второе решение...
        """

        solutions = processor.parse_response(response)
        assert len(solutions) == 2
        assert "1" in solutions
        assert "2" in solutions


class TestLatexCompiler:
    """Тесты для LaTeXCompiler"""

    def test_latex_compiler_init(self):
        """Тест инициализации LaTeXCompiler"""
        from src.api.utils.latex_compiler import LaTeXCompiler

        with tempfile.TemporaryDirectory() as tmpdir:
            compiler = LaTeXCompiler(output_dir=tmpdir)
            assert compiler.output_dir == Path(tmpdir)
            assert compiler.tex_dir == Path(tmpdir) / "tex"
            assert compiler.pdf_dir == Path(tmpdir) / "pdf"

    def test_latex_compiler_create_template(self):
        """Тест создания LaTeX шаблона"""
        from src.api.utils.latex_compiler import LaTeXCompiler

        with tempfile.TemporaryDirectory() as tmpdir:
            compiler = LaTeXCompiler(output_dir=tmpdir)

            latex = compiler.create_latex_template(
                task_id="1", title="Задача 1", solution="Это решение"
            )

            assert "\\documentclass" in latex
            assert "Задача 1" in latex
            assert "Это решение" in latex


# ============================================================================
# CRUD TESTS
# ============================================================================


class TestProjectCRUD:
    """Тесты для ProjectCRUD"""

    def test_create_project(self, test_db):
        """Тест создания проекта"""
        data = {"name": "test", "title": "Test", "subject": "Math", "grade": "7"}
        project = ProjectCRUD.create(test_db, data)

        assert project.name == "test"
        assert project.status == "pending"

    def test_get_project_by_id(self, test_db, sample_project):
        """Тест получения проекта по ID"""
        project = ProjectCRUD.get_by_id(test_db, sample_project.id)

        assert project is not None
        assert project.id == sample_project.id

    def test_get_project_by_name(self, test_db, sample_project):
        """Тест получения проекта по имени"""
        project = ProjectCRUD.get_by_name(test_db, "test_geo7a")

        assert project is not None
        assert project.name == "test_geo7a"

    def test_get_all_projects(self, test_db, sample_project):
        """Тест получения всех проектов"""
        projects = ProjectCRUD.get_all(test_db)

        assert len(projects) >= 1
        assert any(p.id == sample_project.id for p in projects)

    def test_update_project(self, test_db, sample_project):
        """Тест обновления проекта"""
        update_data = {"title": "Новое название"}
        updated = ProjectCRUD.update(test_db, sample_project.id, update_data)

        assert updated.title == "Новое название"

    def test_delete_project(self, test_db, sample_project):
        """Тест удаления проекта"""
        ProjectCRUD.delete(test_db, sample_project.id)

        project = ProjectCRUD.get_by_id(test_db, sample_project.id)
        assert project is None

    def test_update_progress(self, test_db, sample_project):
        """Тест обновления прогресса"""
        ProjectCRUD.update_progress(
            test_db, sample_project.id, completed=5, status="in_progress"
        )

        project = ProjectCRUD.get_by_id(test_db, sample_project.id)
        assert project.completed_batches == 5
        assert project.status == "in_progress"


# ============================================================================
# INTEGRATION TESTS
# ============================================================================


class TestIntegration:
    """Интеграционные тесты"""

    def test_full_project_workflow(self, client, test_db, sample_project_data):
        """Тест полного workflow'а создания и управления проектом"""
        # 1. Создаём проект
        response = client.post("/v1/projects", json=sample_project_data)
        assert response.status_code == 201
        project_data = response.json()
        project_id = project_data["id"]

        # 2. Получаем проект
        response = client.get(f"/v1/projects/{project_id}")
        assert response.status_code == 200

        # 3. Обновляем проект
        update_data = {"title": "Обновленное название"}
        response = client.put(f"/v1/projects/{project_id}", json=update_data)
        assert response.status_code == 200

        # 4. Получаем список проектов
        response = client.get("/v1/projects")
        assert response.status_code == 200
        assert len(response.json()) >= 1

        # 5. Получаем прогресс
        response = client.get(f"/v1/projects/{project_id}/progress")
        assert response.status_code == 200

        # 6. Удаляем проект
        response = client.delete(f"/v1/projects/{project_id}")
        assert response.status_code == 204


# ============================================================================
# PERFORMANCE TESTS
# ============================================================================


class TestPerformance:
    """Тесты производительности"""

    def test_batch_create_projects(self, test_db):
        """Тест массового создания проектов"""
        import time

        start = time.time()

        for i in range(100):
            ProjectCRUD.create(
                test_db,
                {
                    "name": f"project_{i}",
                    "title": f"Project {i}",
                    "subject": "Math",
                    "grade": "7",
                },
            )

        elapsed = time.time() - start

        # Должно выполниться за разумное время (< 5 сек)
        assert elapsed < 5, f"Создание 100 проектов заняло {elapsed}s"

        # Проверяем, что все созданы
        all_projects = ProjectCRUD.get_all(test_db)
        assert len(all_projects) >= 100


if __name__ == "__main__":
    # Запуск тестов
    pytest.main([__file__, "-v"])
