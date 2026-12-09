import logging
from typing import List, Dict, Any

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from src.database.models import Task, Topic

logger = logging.getLogger(__name__)


class TaskSaver:
    """
    Класс для сохранения задач в базу данных.
    Реализует логику UPSERT (обновление существующих или добавление новых).
    """

    def __init__(self, session: Session):
        self.session = session

    def save_tasks(self, tasks: List[Dict[str, Any]]) -> None:
        """
        Сохраняет список задач в БД.
        """
        if not tasks:
            logger.warning("Список задач пуст, нечего сохранять.")
            return

        logger.info(f"Начинаем сохранение {len(tasks)} задач в базу...")

        # 1. Собираем все уникальные темы из полученных задач
        all_topics = set()
        for t in tasks:
            for topic_name in t["topics"]:
                all_topics.add(topic_name)

        # 2. Сохраняем темы (если их еще нет в БД)
        for topic_name in all_topics:
            stmt = select(Topic).where(Topic.name == topic_name)
            existing_topic = self.session.execute(stmt).scalar_one_or_none()

            if not existing_topic:
                new_topic = Topic(name=topic_name)
                self.session.add(new_topic)

        # Делаем flush, чтобы новые темы получили свои ID
        self.session.flush()

        # 3. Загружаем все темы в словарь для быстрого доступа (name -> Topic object)
        topics_map = {t.name: t for t in self.session.execute(select(Topic)).scalars().all()}

        # 4. Сохраняем задачи
        # Используем PostgreSQL-специфичный INSERT ... ON CONFLICT DO UPDATE
        # (Этот код будет работать только с PostgreSQL, что нас устраивает)
        for t in tasks:
            # Пропускаем задачи без сложности (rating=0), чтобы не засорять базу
            if t["difficulty"] == 0:
                continue

            # Формируем данные для вставки
            task_data = {
                "contest_id": t["contest_id"],
                "index": t["index"],
                "name": t["name"],
                "difficulty": t["difficulty"],
                "solved_count": t["solved_count"],
            }

            # Находим объекты тем для этой задачи
            task_topics_objs = [topics_map[name] for name in t["topics"] if name in topics_map]

            # Ищем задачу в БД
            stmt = select(Task).where(
                Task.contest_id == t["contest_id"],
                Task.index == t["index"]
            )
            existing_task = self.session.execute(stmt).scalar_one_or_none()

            if existing_task:
                # Обновляем существующую задачу
                existing_task.solved_count = t["solved_count"]
                existing_task.difficulty = t["difficulty"]
                existing_task.topics = task_topics_objs  # Обновляем связи
            else:
                # Создаем новую задачу
                new_task = Task(**task_data)
                new_task.topics = task_topics_objs
                self.session.add(new_task)

        # Фиксируем изменения в БД
        try:
            self.session.commit()
            logger.info("Все задачи успешно сохранены/обновлены в базе.")
        except Exception as e:
            self.session.rollback()
            logger.error(f"Ошибка при сохранении в БД: {e}")
            raise
