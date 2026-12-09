FROM python:3.13-slim

WORKDIR /app

# Устанавливаем зависимости системы (для psycopg)
RUN apt-get update && apt-get install -y libpq-dev gcc && rm -rf /var/lib/apt/lists/*

# Копируем и устанавливаем зависимости Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем код проекта
COPY . .

# Команда по умолчанию (будет переопределена в docker-compose)
CMD ["python", "-m", "src.main"]
