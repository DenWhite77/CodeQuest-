import pytest
from src.parser.codeforces import CodeforcesParser


def test_parser_initialization():
    """Проверяет, что парсер успешно создается."""
    parser = CodeforcesParser()
    assert parser.BASE_URL == "https://codeforces.com/api/problemset.problems"


def test_fetch_problems_returns_list():
    """
    Проверяет, что метод fetch_problems возвращает список.
    Это интеграционный тест, он делает реальный запрос к API.
    """
    parser = CodeforcesParser()
    tasks = parser.fetch_problems()
    assert isinstance(tasks, list)

    # Если задачи есть, проверяем структуру первой из них
    if tasks:
        first_task = tasks[0]
        assert "contest_id" in first_task
        assert "index" in first_task
        assert "name" in first_task
        assert "difficulty" in first_task
        assert "solved_count" in first_task
        assert "topics" in first_task
