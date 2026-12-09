# CodeQuest 🚀

**CodeQuest** — это backend-сервис и Telegram-бот для автоматического сбора задач с платформы Codeforces и подбора задач по сложности и темам.

## 📋 Возможности

- Автоматический парсинг задач с Codeforces (через официальное API).
- Хранение задач в PostgreSQL (SQLAlchemy).
- Обновление данных каждый час (APScheduler).
- Telegram-бот для поиска задач:
  - Подбор 10 задач по выбранной сложности и теме (без пересечений по контестам).
  - Поиск задачи по названию с полной информацией.
- Полное покрытие тестами (pytest).
- CI/CD через GitHub Actions (зеленая галочка).
- Docker и Docker-compose для быстрого развертывания.

## 🛠️ Стек технологий

- **Python 3.13**
- **PostgreSQL** + **SQLAlchemy** (ORM)
- **Aiogram** (Telegram Bot)
- **APScheduler** (планировщик задач)
- **Docker** / **Docker-compose**
- **Pytest** (тестирование)
- **Alembic** (миграции БД)

## 🚀 Установка и запуск

1. Клонируйте репозиторий:
 
   git clone https://github.com/YOUR_USERNAME/CodeQuest.git
   cd CodeQuest
   
2. Создайте файл .env на основе .env.example и заполните токен бота:
  
    BOT_TOKEN=your_bot_token_here

3. Запустите проект через Docker-compose:

    docker-compose up --build -d

4. Готово! Бот доступен в Telegram. Парсер обновляет данные каждый час автоматически.


## 🧪 Тестирование

Запуск тестов:
pytest tests/ -v

## 📄 Лицензия

MIT

## Автор
DenWhite77
