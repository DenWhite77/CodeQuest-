from unittest.mock import AsyncMock, MagicMock, patch
import pytest
from src.bot.handlers import cmd_start, cmd_find, cmd_search


@pytest.mark.asyncio
async def test_cmd_start():
    """Проверяет команду /start."""
    mock_message = AsyncMock()
    await cmd_start(mock_message)
    mock_message.answer.assert_called_once()


@pytest.mark.asyncio
@patch("src.bot.handlers.SessionLocal")
async def test_cmd_find(mock_session):
    """Проверяет команду /find (с моком базы)."""
    mock_db = MagicMock()
    mock_session.return_value = mock_db
    mock_db.query.return_value.order_by.return_value.all.return_value = []

    mock_message = AsyncMock()
    mock_state = AsyncMock()

    await cmd_find(mock_message, mock_state)
    mock_message.answer.assert_called_once()


@pytest.mark.asyncio
@patch("src.bot.handlers.SessionLocal")
async def test_cmd_search_with_query(mock_session):
    """Проверяет команду /search с запросом."""
    # Настраиваем мок БД
    mock_db = MagicMock()
    mock_session.return_value = mock_db

    # Мокаем результат поиска (пустой список)
    mock_db.query.return_value.filter.return_value.limit.return_value.all.return_value = []

    # Создаем фейковое сообщение
    mock_message = AsyncMock()
    mock_message.text = "/search TestTask"

    # Вызываем функцию
    await cmd_search(mock_message)

    # Проверяем, что бот ответил
    mock_message.answer.assert_called_once()
