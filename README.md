# PdfExcelPhotoAiHub_FastAPI - AI-Powered Solution Workbook Generator

<div align="center">

[![FastAPI](https://img.shields.io/badge/FastAPI-0.104-009688?style=flat-square&logo=fastapi)](https://fastapi.tiangolo.com/)
[![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python)](https://www.python.org/)
[![Docker](https://img.shields.io/badge/Docker-Available-2496ED?style=flat-square&logo=docker)](https://www.docker.com/)
[![License](https://img.shields.io/badge/License-MIT-4CAF50?style=flat-square)](LICENSE)

**Transform textbooks into comprehensive AI-powered solution workbooks with PDF generation, LaTeX compilation, and intelligent task processing.**

[Features](#features) • [Quick Start](#quick-start) • [Documentation](#documentation) • [Architecture](#architecture)

</div>

---

## 📋 Overview

SolutionHub is a powerful backend API designed to automate the creation of solution workbooks from textbooks. It leverages Claude AI for intelligent content analysis, generates professional PDFs with LaTeX, processes Excel-based task definitions, and manages complex project workflows.

**Perfect for:**
- Educational institutions creating solution manuals
- Publishing companies automating workbook generation
- E-learning platforms building interactive content
- Content creators scaling solution production

## ✨ Features

### Core Capabilities
- 📚 **PDF Book Management** - Upload, store, and manage textbook files
- 🤖 **AI Integration** - Claude AI-powered content analysis and solution generation
- 📊 **Excel Task Processing** - Bulk import and process tasks from Excel workbooks
- 📄 **Professional PDF Generation** - Generate publication-quality solution PDFs
- 🧮 **LaTeX Compilation** - Seamless LaTeX rendering with MiKTeX support
- 🖼️ **Image Processing** - Automatic image extraction and optimization
- 📁 **Project Management** - Organize tasks, theories, and batches into projects
- 🔄 **Batch Processing** - Efficient multi-document processing pipelines

### Technical Highlights
- RESTful API with FastAPI
- PostgreSQL database with Alembic migrations
- Docker & Docker Compose support
- Nginx reverse proxy configuration
- Comprehensive CRUD operations
- Modular service architecture

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- PostgreSQL 12+
- Docker & Docker Compose (optional)
- Pipenv or pip

### Local Development Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/Ambassador-of-programming/PdfExcelPhotoAiHub_FastAPI.git
   cd PdfExcelPhotoAiHub_FastAPI
   ```

2. **Install dependencies**
   ```bash
   pipenv install
   # or
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration:
   # - DATABASE_URL
   # - CLAUDE_API_KEY
   # - Other settings
   ```

4. **Initialize the database**
   ```bash
   alembic upgrade head
   ```

5. **Run the development server**
   ```bash
   uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
   ```

   API will be available at: http://localhost:8000
   Interactive docs: http://localhost:8000/docs

### Docker Deployment

1. **Build and run with Docker Compose**
   ```bash
   docker-compose up -d
   ```

2. **Access the application**
   - API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

## 📁 Project Structure

```
solutionhub/
Andreevich_FastAPI
├─ .ruff_cache
├─ alembic/
├─ alembic.ini
├─ CHANGELOG.md
├─ CONTRIBUTING.md
├─ docker-compose.yml
├─ Dockerfile
├─ LICENSE
├─ nginx.conf
├─ Pipfile
├─ pyproject.toml
├─ README.md
├─ scripts
├─ SECURITY.md
├─ src
│  ├─ api
│  │  ├─ crud
│  │  │  ├─ batch_crud.py
│  │  │  ├─ crud.py
│  │  │  ├─ project_crud.py
│  │  │  ├─ task_crud.py
│  │  │  ├─ theory_crud.py
│  │  │  └─ __init__.py
│  │  ├─ database
│  │  ├─ models
│  │  │  ├─ models.py
│  │  │  ├─ schemas.py
│  │  │  └─ __init__.py
│  │  ├─ router
│  │  │  ├─ api.py
│  │  │  ├─ cloude.py
│  │  │  └─ projects.py
│  │  ├─ services
│  │  │  ├─ ai_service.py
│  │  │  └─ __init__.py
│  │  └─ utils
│  │     ├─ batch_processor.py
│  │     ├─ claude_helpers.py
│  │     ├─ download_handlers.py
│  │     ├─ excel_helpers.py
│  │     ├─ excel_loader.py
│  │     ├─ file_helpers.py
│  │     ├─ image_collector.py
│  │     ├─ image_helpers.py
│  │     ├─ latex_compiler.py
│  │     ├─ pdf_format_helpers.py
│  │     ├─ pdf_generator.py
│  │     ├─ project_setup.py
│  │     └─ __init__.py
│  ├─ database.py
│  ├─ main.py
│  └─ __init__.py
├─ tests
│  ├─ test_comprehensive.py
│  └─ __init__.py
└─ ttf
   ├─ COPYRIGHT.txt
   ├─ DejaVuSans-Bold.ttf
   ├─ DejaVuSans-BoldOblique.ttf
   ├─ DejaVuSans-ExtraLight.ttf
   ├─ DejaVuSans-Oblique.ttf
   ├─ DejaVuSans.ttf
   └─ LICENSE.txt
```

## 🔌 API Endpoints

### 📚 Books Management

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/v1/books` | Upload a new PDF textbook with title and description |
| `GET` | `/v1/books` | Get list of all uploaded books with pagination (skip, limit) |
| `GET` | `/v1/books/{book_id}` | Get detailed information about a specific book |
| `PUT` | `/v1/books/{book_id}` | Update book metadata (title, description) |
| `DELETE` | `/v1/books/{book_id}` | Delete book and all its compressed versions from disk and database |

### 📦 PDF Compression

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/v1/books/{book_id}/compress` | Compress PDF with specified level (low/medium/high) and save info to database |
| `GET` | `/v1/books/{book_id}/compressed` | Get all compressed versions of a specific book |
| `GET` | `/v1/compressed-books` | Get list of all compressed PDFs with pagination |
| `DELETE` | `/v1/compressed-books/{compressed_id}` | Delete specific compressed PDF version |

### 💬 Prompts Management

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/v1/prompts` | Create new AI prompt with category and content |
| `GET` | `/v1/prompts` | Get all prompts with optional category filtering |
| `GET` | `/v1/prompts/{prompt_id}` | Get specific prompt by ID |
| `PUT` | `/v1/prompts/{prompt_id}` | Update prompt content and metadata |
| `DELETE` | `/v1/prompts/{prompt_id}` | Delete prompt |
| `GET` | `/v1/prompts/category/{category}` | Get all prompts of specific category |

### 🤖 AI Processing

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/v1/ai/process` | Process PDF with AI using book_id, prompt_id and model selection. Generates result PDF |
| `GET` | `/v1/ai/requests` | Get list of all AI processing requests with status |
| `GET` | `/v1/ai/requests/{request_id}` | Get detailed info about specific AI request including result |
| `POST` | `/v1/ai/process-with-excel` | Advanced AI processing: combine PDF book + Excel data + prompt. Supports multiple PDF output formats |
| `POST` | `/v1/photos_cloude_text` | Analyze uploaded photos/images with Claude AI model and custom prompt. Returns text analysis |

### 📋 Projects Management

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/v1/projects` | Create new project with name, Excel file path, and textbook directory |
| `GET` | `/v1/projects` | Get list of all projects with optional status filtering |
| `GET` | `/v1/projects/{project_id}` | Get detailed project information |
| `PUT` | `/v1/projects/{project_id}` | Update project configuration |
| `DELETE` | `/v1/projects/{project_id}` | Delete entire project |
| `POST` | `/v1/projects/{project_id}/validate` | Validate project Excel file and get statistics |
| `GET` | `/v1/projects/{project_id}/progress` | Get overall project progress and batch completion stats |

### 📑 Project Tasks

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/v1/projects/{project_id}/tasks` | Get all tasks in project with status filtering |
| `GET` | `/v1/projects/{project_id}/tasks/{task_id}` | Get specific task details and solution status |

### 📚 Project Batches

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/v1/projects/{project_id}/batches` | Get all batches in project with pagination |
| `GET` | `/v1/projects/{project_id}/batches/{batch_id}/progress` | Get batch processing progress and task statistics |

### 📖 Project Theory

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/v1/projects/{project_id}/theories` | Get all theory materials in project |

### 🔧 Project Setup & Structure

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/setup/{project_name}` | Create project folder structure (textbook, competitor, output, excel, logs directories) |
| `GET` | `/project-structure/{project_name}` | Get information about project folder structure and disk usage |
| `POST` | `/upload-excel/{project_name}` | Upload Excel file to project. Stores in project-specific Excel folder |
| `GET` | `/excel-files/{project_name}` | Get list of all Excel files in project with metadata |
| `DELETE` | `/excel-files/{project_name}/{filename}` | Delete specific Excel file from project |

---

**Interactive API Documentation:** Visit `/docs` (Swagger UI) or `/redoc` (ReDoc) after starting the server for complete request/response examples and schema details.

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the project root:

```bash
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/solutionhub

# Claude AI
CLAUDE_API_KEY=your-api-key-here
CLAUDE_MODEL=claude-3-sonnet-20240229

# Application
DEBUG=false
LOG_LEVEL=info
SECRET_KEY=your-secret-key

# File Paths
UPLOAD_FOLDER=book
RESULTS_FOLDER=results_pdf
```

## 🛠️ Development

### Running Tests
```bash
pytest tests/ -v
```

### Database Migrations
```bash
# Create new migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head

# Rollback migration
alembic downgrade -1
```

### Code Style
```bash
# Format code with Ruff
ruff format src/ tests/

# Lint code
ruff check src/ tests/
```

## 📦 Dependencies

### Core
- **FastAPI** - Modern web framework
- **SQLAlchemy** - ORM database toolkit
- **Pydantic** - Data validation
- **Uvicorn** - ASGI server

### Processing
- **reportlab** - PDF generation
- **openpyxl** - Excel file handling
- **Pillow** - Image processing
- **pypdf** - PDF manipulation

### External APIs
- **Anthropic** - Claude AI integration

### Utilities
- **Alembic** - Database migrations
- **python-dotenv** - Environment variables
- **psycopg2** - PostgreSQL adapter

## 🚢 Deployment

### Docker Compose
```bash
docker-compose up -d
```

### Nginx Configuration
The included `nginx.conf` provides reverse proxy configuration for production deployment.

### Health Checks
```bash
curl http://localhost:8000/health
```

## 📚 Documentation

- [API Documentation](http://localhost:8000/docs) - Interactive Swagger UI
- [Database Schema](docs/database.md) - Entity relationships
- [Architecture Guide](docs/architecture.md) - System design patterns
- [Deployment Guide](docs/deployment.md) - Production setup

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👥 Authors

- **Andreevich** - Initial development and architecture

## 🤝 Support

For issues, questions, or suggestions:
- Open an [Issue](https://github.com/yourusername/solutionhub/issues)
- Start a [Discussion](https://github.com/yourusername/solutionhub/discussions)
- Email: your.email@example.com

## 🗺️ Roadmap

- [ ] User authentication and authorization
- [ ] Advanced batch scheduling
- [ ] Real-time progress tracking with WebSockets
- [ ] Multi-language support
- [ ] Custom template system
- [ ] Integration with more AI models
- [ ] Mobile app API

## 🙏 Acknowledgments

- FastAPI community for the excellent framework
- Claude AI for powerful content analysis
- PostgreSQL for reliable data storage

---

<div align="center">

**[⬆ back to top](#solutionhub---ai-powered-solution-workbook-generator)**

</div>