from src.config import settings

def test_settings_loaded():
    """Проверяет, что настройки загружаются."""
    assert settings.DB_NAME == "codequest"
    assert settings.DB_USER == "postgres"
    assert settings.PARSER_INTERVAL_HOURS == 1

def test_database_url_format():
    """Проверяет, что URL для БД формируется правильно."""
    url = settings.database_url
    assert url.startswith("postgresql+psycopg://")
    assert "codequest" in url
    