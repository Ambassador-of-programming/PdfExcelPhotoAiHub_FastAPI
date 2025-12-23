from pathlib import Path

import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from src.api.router.api import api
from src.api.router.cloude import cloude_api
from src.api.router.projects import projects_api

app = FastAPI(
    title="Andreevich FastAPI",
    description="API для управления PDF книгами, промптами и проектами решебников",
    version="2.0.0",
)


# Register routes
app.include_router(api, prefix="/v1")
app.include_router(cloude_api, prefix="/v1")
app.include_router(projects_api, prefix="/v1")

# Статические файлы для скачивания PDF

results_dir = Path("results_pdf")
results_dir.mkdir(exist_ok=True)
app.mount("/results_pdf", StaticFiles(directory="results_pdf"), name="results_pdf")

# Монтируем директорию с загруженными книгами
books_dir = Path("book")
books_dir.mkdir(exist_ok=True)
app.mount("/books_download", StaticFiles(directory="book"), name="books_download")

# Монтируем директорию со сжатыми файлами
compressed_dir = Path("book")  # они там же сохраняются
app.mount(
    "/compressed_download", StaticFiles(directory="book"), name="compressed_download"
)

if __name__ == "__main__":
    uvicorn.run("main:app", port=8000, reload=True, host="0.0.0.0")
