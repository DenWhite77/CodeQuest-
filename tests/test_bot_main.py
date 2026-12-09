import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from src.bot.main import main


@pytest.mark.asyncio
@patch("src.bot.main.Bot")
@patch("src.bot.main.Dispatcher")
async def test_bot_main(mock_dispatcher, mock_bot):
    """Проверяет, что функция запуска бота вызывает polling."""
    # Настраиваем моки
    mock_bot_instance = AsyncMock()
    mock_bot.return_value = mock_bot_instance

    mock_dp_instance = AsyncMock()
    mock_dispatcher.return_value = mock_dp_instance

    # Вызываем функцию
    await main()

    # Проверяем, что polling был запущен
    mock_dp_instance.start_polling.assert_called_once()
    # Проверяем, что сессия была закрыта
    mock_bot_instance.session.close.assert_called_once()
