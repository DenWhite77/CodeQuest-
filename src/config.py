from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Настройки базы данных
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_USER: str = "postgres"
    DB_PASSWORD: str = "postgres"
    DB_NAME: str = "codequest"

    # Токен Telegram-бота (пока оставим пустым)
    BOT_TOKEN: str = ""

    # Интервал парсинга в часах
    PARSER_INTERVAL_HOURS: int = 1

    # Строка подключения для SQLAlchemy (собирается автоматически)
    @property
    def database_url(self) -> str:
        # Обрати внимание: используем postgresql+psycopg:// (наш новый драйвер)
        return (
            f"postgresql+psycopg://{self.DB_USER}:{self.DB_PASSWORD}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        )

    # Указываем, что настройки читаются из файла .env
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )


# Создаем глобальный объект настроек
settings = Settings()
