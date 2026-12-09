from unittest.mock import patch, MagicMock
from src.main import run_parsing_job, main
import pytest


@patch("src.main.CodeforcesParser")
@patch("src.main.SessionLocal")
def test_run_parsing_job_success(mock_session, mock_parser):
    """Проверяет, что функция парсинга выполняется без ошибок."""
    # Настраиваем мок парсера
    mock_parser_instance = mock_parser.return_value
    mock_parser_instance.fetch_problems.return_value = [
        {"contest_id": 1, "index": "A", "name": "Test", "difficulty": 800, "solved_count": 10, "topics": []}]

    # Настраиваем мок сессии
    mock_db = MagicMock()
    mock_session.return_value = mock_db

    # Вызываем функцию
    run_parsing_job()

    # Проверяем, что парсер вызывался
    mock_parser_instance.fetch_problems.assert_called_once()


@patch("src.main.BackgroundScheduler")
@patch("src.main.run_parsing_job")
def test_main_starts_scheduler(mock_run_parsing, mock_scheduler):
    """Проверяет, что main запускает планировщик."""
    mock_scheduler_instance = mock_scheduler.return_value

    # Мы не хотим, чтобы тест завис в бесконечном цикле,
    # поэтому используем side_effect, чтобы выйти из цикла.
    # Но так как наш код ловит SystemExit, мы просто выйдем из функции.
    with patch("src.main.time.sleep", side_effect=KeyboardInterrupt):
        main()  # Вызываем без pytest.raises, так как исключение проглотится внутри

    # Проверяем, что планировщик был создан и запущен
    mock_scheduler_instance.add_job.assert_called_once()
    mock_scheduler_instance.start.assert_called_once()
    mock_run_parsing.assert_called_once()


@patch("src.main.CodeforcesParser")
@patch("src.main.SessionLocal")
def test_run_parsing_job_exception(mock_session, mock_parser):
    """Проверяет обработку ошибки при парсинге."""
    # Настраиваем мок парсера так, чтобы он выбросил исключение
    mock_parser_instance = mock_parser.return_value
    mock_parser_instance.fetch_problems.side_effect = Exception("Test error")

    mock_db = MagicMock()
    mock_session.return_value = mock_db

    # Вызываем функцию (она должна поймать ошибку и не упасть)
    run_parsing_job()

    # Проверяем, что парсер вызывался
    mock_parser_instance.fetch_problems.assert_called_once()
