import logging
import time
from apscheduler.schedulers.background import BackgroundScheduler

from src.database.session import SessionLocal
from src.parser.codeforces import CodeforcesParser
from src.parser.saver import TaskSaver
from src.config import settings

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


def run_parsing_job():
    """Функция, которая будет запускаться планировщиком каждый час."""
    logger.info("Запуск планового парсинга Codeforces...")

    db = SessionLocal()
    try:
        parser = CodeforcesParser()
        tasks = parser.fetch_problems()

        if tasks:
            saver = TaskSaver(db)
            saver.save_tasks(tasks)
            logger.info("Плановый парсинг успешно завершен.")
        else:
            logger.warning(
                "Не удалось получить задачи. Пропускаем обновление."
            )
    except Exception as e:
        logger.error(f"Ошибка во время планового парсинга: {e}")
    finally:
        db.close()


def main():
    """Точка входа для сервиса парсинга."""
    print("=== ЗАПУСК ПАРСЕРА ===")
    logger.info("Запуск сервиса парсинга...")

    # Запускаем парсинг сразу при старте
    run_parsing_job()

    # Настраиваем планировщик
    scheduler = BackgroundScheduler()
    scheduler.add_job(
        run_parsing_job, "interval", hours=settings.PARSER_INTERVAL_HOURS
    )
    scheduler.start()

    print("=== ПЛАНИРОВЩИК ЗАПУЩЕН, ЖДЕМ ===")
    logger.info(
        f"Планировщик запущен. Интервал: {settings.PARSER_INTERVAL_HOURS} час(ов)."
    )

    try:
        # Бесконечный цикл, чтобы программа не завершалась
        while True:
            time.sleep(1)
    except (KeyboardInterrupt, SystemExit):
        logger.info("Сервис парсинга остановлен.")
        scheduler.shutdown()


if __name__ == "__main__":
    main()
