from typing import List

from sqlalchemy import Column, ForeignKey, Integer, String, Table
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """
    Базовый класс для всех моделей SQLAlchemy.
    Использует декларативный стиль (SQLAlchemy 2.0).
    """

    pass


# Ассоциативная таблица для связи "Многие ко многим" (Задачи <-> Темы).
# В реляционной БД нельзя просто так хранить список строк в одной колонке,
# поэтому мы создаем промежуточную таблицу.
task_topics = Table(
    "task_topics",
    Base.metadata,
    Column(
        "task_id", ForeignKey("tasks.id", ondelete="CASCADE"), primary_key=True
    ),
    Column(
        "topic_id",
        ForeignKey("topics.id", ondelete="CASCADE"),
        primary_key=True,
    ),
)


class Task(Base):
    """
    Модель задачи с сайта Codeforces.
    """

    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(primary_key=True)

    # ID контеста (например, 1234)
    contest_id: Mapped[int] = mapped_column(Integer, index=True)

    # Буква задачи в контесте (например, "A", "B", "C1")
    index: Mapped[str] = mapped_column(String(5))

    # Название задачи (например, "Watermelon")
    name: Mapped[str] = mapped_column(String(255))

    # Сложность (например, 800, 1500)
    difficulty: Mapped[int] = mapped_column(Integer)

    # Количество решений (может быть 0, если задача новая)
    solved_count: Mapped[int] = mapped_column(Integer, default=0)

    # Связь с темами (список тем)
    topics: Mapped[List["Topic"]] = relationship(
        secondary=task_topics,
        back_populates="tasks",
        lazy="selectin",  # Позволяет сразу подгружать темы при запросе задачи
    )

    def __repr__(self) -> str:
        return (
            f"<Task(contest_id={self.contest_id}, "
            f"index={self.index}, name={self.name})>"
        )


class Topic(Base):
    """
    Модель темы (тега) задачи. Например: "математика", "графы", "жадные алгоритмы".
    """

    __tablename__ = "topics"

    id: Mapped[int] = mapped_column(primary_key=True)

    # Название темы (уникальное)
    name: Mapped[str] = mapped_column(String(100), unique=True)

    # Обратная связь с задачами
    tasks: Mapped[List["Task"]] = relationship(
        secondary=task_topics, back_populates="topics", lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<Topic(name={self.name})>"
