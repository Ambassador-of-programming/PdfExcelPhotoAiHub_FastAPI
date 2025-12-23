# Используем Python на базе Debian Bookworm
FROM python:3.11-bookworm

# Установка рабочей директории
WORKDIR /app

# Установка системных зависимостей
RUN apt-get update && apt-get install -y --no-install-recommends \
    postgresql-client \
    libpq-dev \
    python3-dev \
    libpoppler-cpp-dev \
    libmagic1 \
    gcc \
    g++ \
    make \
    curl \
    wget \
    gnupg \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Установка MiKTeX для Debian Bookworm
RUN curl -fsSL https://miktex.org/download/key | gpg --dearmor -o /usr/share/keyrings/miktex.gpg && \
    echo "deb [signed-by=/usr/share/keyrings/miktex.gpg] https://miktex.org/download/debian bookworm universe" | tee /etc/apt/sources.list.d/miktex.list && \
    apt-get update && \
    apt-get install -y --no-install-recommends miktex && \
    rm -rf /var/lib/apt/lists/*

# Завершение установки MiKTeX
# ВАЖНО: Настройка MiKTeX
RUN miktexsetup finish && \
    initexmf --admin --set-config-value [MPM]AutoInstall=1 && \
    mpm --admin --update-db && \
    mpm --admin --update && \
    initexmf --admin --update-fndb

# Установка необходимых пакетов LaTeX
RUN mpm --admin --install=fontspec \
    --install=polyglossia \
    --install=amsmath \
    --install=amssymb \
    --install=graphicx \
    --install=hyperref \
    --install=geometry \
    --install=xetex
    
# Установка шрифтов
RUN apt-get update && apt-get install -y \
    fonts-dejavu \
    fonts-dejavu-core \
    fonts-dejavu-extra \
    && fc-cache -fv \
    && rm -rf /var/lib/apt/lists/*

# Добавляем MiKTeX в PATH
ENV PATH="/root/bin:${PATH}"

# Копируем файлы требований
COPY Pipfile Pipfile.lock ./

# Установка pipenv и зависимостей
RUN pip install --no-cache-dir pipenv && \
    pipenv install --deploy --ignore-pipfile --system

# Копируем исходный код приложения
COPY . .

# Создаем необходимые директории
RUN mkdir -p book results_pdf logs alembic/versions

# Экспонируем порт
EXPOSE 8000

# Запуск приложения через uvicorn
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]