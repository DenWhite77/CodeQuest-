from src.database.models import Task, Topic
from src.database.session import get_db


def test_task_model_creation():
    """Проверяет создание модели Task."""
    task = Task(
        contest_id=1,
        index="A",
        name="Test Task",
        difficulty=800,
        solved_count=10
    )
    assert task.name == "Test Task"
    assert task.difficulty == 800
    assert task.contest_id == 1


def test_topic_model_creation():
    """Проверяет создание модели Topic."""
    topic = Topic(name="math")
    assert topic.name == "math"


def test_get_db_yields_session():
    """Проверяет, что генератор сессий работает и закрывается."""
    gen = get_db()
    db = next(gen)
    assert db is not None
    try:
        next(gen)  # Закрываем сессию
    except StopIteration:
        pass
