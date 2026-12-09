from unittest.mock import MagicMock
from src.parser.saver import TaskSaver

def test_saver_init():
    """Проверяет инициализацию TaskSaver."""
    mock_db = MagicMock()
    saver = TaskSaver(mock_db)
    assert saver.session == mock_db

def test_save_tasks_empty():
    """Проверяет, что пустой список задач не вызывает ошибок."""
    mock_db = MagicMock()
    saver = TaskSaver(mock_db)
    saver.save_tasks([])
    # Если не упало — значит, всё хорошо


def test_save_tasks_with_data():
    """Проверяет сохранение задач (с моками БД)."""
    mock_db = MagicMock()
    saver = TaskSaver(mock_db)

    tasks = [{
        "contest_id": 1,
        "index": "A",
        "name": "Test",
        "difficulty": 800,
        "solved_count": 10,
        "topics": ["math"]
    }]

    # Вызываем сохранение (моки не дадут реально лезть в БД)
    saver.save_tasks(tasks)

    # Проверяем, что были вызовы
    assert mock_db.add.called or mock_db.commit.called or mock_db.execute.called
