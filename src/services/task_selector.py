import logging
from typing import List
from sqlalchemy.orm import Session

from src.database.models import Task, Topic

logger = logging.getLogger(__name__)


def get_tasks_by_topic_and_difficulty(
        db: Session,
        topic_id: int,
        difficulty: int,
        limit: int = 10
) -> List[Task]:
    """
    Подбирает задачи по теме и сложности,
    исключая пересечения по контестам (каждая задача из уникального контеста).
    """
    # 1. Получаем все задачи, подходящие по теме и сложности
    query = (
        db.query(Task)
        .join(Task.topics)
        .filter(Topic.id == topic_id)
        .filter(Task.difficulty == difficulty)
        .order_by(Task.solved_count.desc())  # Сначала самые популярные
    )

    all_matching_tasks = query.all()

    # 2. Фильтруем, чтобы не было двух задач из одного контеста
    selected_tasks = []
    seen_contest_ids = set()

    for task in all_matching_tasks:
        if task.contest_id not in seen_contest_ids:
            selected_tasks.append(task)
            seen_contest_ids.add(task.contest_id)

        if len(selected_tasks) >= limit:
            break

    logger.info(f"Найдено {len(selected_tasks)} задач для темы {topic_id} и сложности {difficulty}")
    return selected_tasks
