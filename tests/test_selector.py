import pytest
from unittest.mock import MagicMock
from src.services.task_selector import get_tasks_by_topic_and_difficulty


def test_selector_filters_by_unique_contest():
    """
    Проверяет, что алгоритм подбора не выдает две задачи из одного контеста.
    Использует мок (заглушку) вместо реальной БД.
    """
    # Создаем фейковые задачи
    task1 = MagicMock(contest_id=100, difficulty=800)
    task2 = MagicMock(contest_id=100, difficulty=800)  # Тот же контест!
    task3 = MagicMock(contest_id=200, difficulty=800)

    # Создаем мок сессии БД
    mock_db = MagicMock()
    mock_query = mock_db.query.return_value
    mock_join = mock_query.join.return_value
    mock_filter = mock_join.filter.return_value
    mock_filter2 = mock_filter.filter.return_value
    mock_order = mock_filter2.order_by.return_value
    mock_order.all.return_value = [task1, task2, task3]

    # Вызываем нашу функцию
    result = get_tasks_by_topic_and_difficulty(
        mock_db, topic_id=1, difficulty=800
    )

    # Ожидаем, что в результате будет только 2 задачи (task1 и task3),
    # так как task2 из того же контеста, что и task1.
    assert len(result) == 2
    assert result[0] == task1
    assert result[1] == task3
