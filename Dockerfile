# Используем официальный легковесный образ Python
FROM python:3.11-slim as builder

# Устанавливаем системные зависимости
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Устанавливаем рабочую директорию
WORKDIR /app

# Копируем файл зависимостей
COPY requirements.txt .

# Устанавливаем зависимости Python
RUN pip install --no-cache-dir --user -r requirements.txt

# Финальный этап
FROM python:3.11-slim

# Устанавливаем рабочую директорию
WORKDIR /app

# Копируем установленные зависимости из builder
COPY --from=builder /root/.local /root/.local

# Копируем исходный код приложения
COPY ./app ./app

# Убедимся, что скрипты в .local доступны в PATH
ENV PATH=/root/.local/bin:$PATH

# Открываем порт
EXPOSE 8080

# Переменные окружения
ENV FLASK_APP=app.main
ENV FLASK_DEBUG=false
ENV HOST=0.0.0.0
ENV PORT=8080

# Запускаем приложение через Gunicorn
CMD ["gunicorn", "--bind", "0.0.0.0:8080", "--workers", "2", "app.main:create_app()"]