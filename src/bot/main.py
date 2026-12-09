import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.client.session.aiohttp import AiohttpSession

from src.config import settings
from src.bot import handlers

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


async def main():
    """Точка входа для запуска Telegram-бота."""
    print("Запуск Telegram-бота...")
    logger.info("Запуск Telegram-бота...")

    # Создаем сессию с прокси, если нужно (для VPN)
    session = AiohttpSession()

    # Инициализируем бота с токеном из настроек
    bot = Bot(token=settings.BOT_TOKEN, session=session)

    # Хранилище состояний (в памяти) для FSM (машины состояний)
    storage = MemoryStorage()

    # Диспетчер для обработки сообщений
    dp = Dispatcher(storage=storage)

    # Подключаем роутеры (обработчики) из handlers.py
    dp.include_router(handlers.router)

    print("Роутеры подключены. Запуск polling...")
    logger.info("Роутеры подключены. Запуск polling...")

    # Запускаем бота в режиме polling (постоянного опроса)
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()
        logger.info("Бот остановлен.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Бот выключен пользователем.")
