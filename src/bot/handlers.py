import logging

from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from src.database.session import SessionLocal
from src.database.models import Task, Topic
from src.services.task_selector import get_tasks_by_topic_and_difficulty

logger = logging.getLogger(__name__)
router = Router()


class SearchStates(StatesGroup):
    """Состояния для пошагового поиска."""

    waiting_for_topic = State()
    waiting_for_difficulty = State()


@router.message(Command("start"))
async def cmd_start(message: types.Message):
    """Обработчик команды /start."""
    await message.answer(
        "Привет! Я бот CodeQuest. 🚀\n"
        "Я помогу тебе найти задачи на Codeforces.\n\n"
        "Доступные команды:\n"
        "/find - подобрать задачи по теме и сложности\n"
        "/search <название> - найти задачу по названию"
    )


@router.message(Command("find"))
async def cmd_find(message: types.Message, state: FSMContext):
    """Начинает процесс подбора задачи по теме."""
    db = SessionLocal()
    try:
        # Получаем все уникальные темы из БД
        topics = db.query(Topic).order_by(Topic.name).all()
        if not topics:
            await message.answer("База данных пуста. Попробуйте позже.")
            return

        # Создаем inline-клавиатуру с темами (разбиваем на ряды по 2 кнопки для красоты)
        keyboard_buttons = []
        for i in range(0, len(topics), 2):
            row = []
            row.append(
                types.InlineKeyboardButton(
                    text=topics[i].name, callback_data=f"topic_{topics[i].id}"
                )
            )
            if i + 1 < len(topics):
                row.append(
                    types.InlineKeyboardButton(
                        text=topics[i + 1].name,
                        callback_data=f"topic_{topics[i + 1].id}",
                    )
                )
            keyboard_buttons.append(row)

        keyboard = types.InlineKeyboardMarkup(inline_keyboard=keyboard_buttons)

        await message.answer("Выберите тему:", reply_markup=keyboard)
        await state.set_state(SearchStates.waiting_for_topic)
    finally:
        db.close()


@router.callback_query(F.data.startswith("topic_"))
async def process_topic_selection(
    callback: types.CallbackQuery, state: FSMContext
):
    """Обрабатывает выбор темы и запрашивает сложность."""
    topic_id = int(callback.data.split("_")[1])

    # Сохраняем выбранную тему в состоянии
    await state.update_data(topic_id=topic_id)

    # Создаем клавиатуру для выбора сложности
    difficulties = [800, 1000, 1200, 1400, 1600, 1800, 2000, 2200, 2400]
    keyboard = types.InlineKeyboardMarkup(
        inline_keyboard=[
            [
                types.InlineKeyboardButton(
                    text=str(d), callback_data=f"diff_{d}"
                )
            ]
            for d in difficulties
        ]
    )

    await callback.message.edit_text(
        "Выберите сложность:", reply_markup=keyboard
    )
    await state.set_state(SearchStates.waiting_for_difficulty)
    await callback.answer()


@router.callback_query(
    F.data.startswith("diff_"), SearchStates.waiting_for_difficulty
)
async def process_difficulty_selection(
    callback: types.CallbackQuery, state: FSMContext
):
    """Обрабатывает выбор сложности и выдает подборку задач."""
    difficulty = int(callback.data.split("_")[1])
    data = await state.get_data()
    topic_id = data.get("topic_id")

    db = SessionLocal()
    try:
        # Получаем подборку задач через наш сервис
        tasks = get_tasks_by_topic_and_difficulty(
            db, topic_id, difficulty, limit=10
        )

        if not tasks:
            await callback.message.edit_text(
                "😔 Задач с такими параметрами не найдено. Попробуйте другие."
            )
            return

        response_text = (
            f"📋 Подборка задач (Тема ID: {topic_id}, "
            f"Сложность: {difficulty}):\n\n"
        )
        for t in tasks:
            response_text += (
                f"🔹 {t.name} (Контест: {t.contest_id}, {t.index})\n"
            )

        await callback.message.edit_text(response_text)
    finally:
        db.close()
        await state.clear()
        await callback.answer()


@router.message(Command("search"))
async def cmd_search(message: types.Message):
    """Поиск задачи по названию."""
    # Получаем текст после команды /search
    query = message.text.replace("/search", "").strip()

    if not query:
        await message.answer(
            "Пожалуйста, укажите название задачи после команды. "
            "Пример: `/search Watermelon`"
        )
        return

    db = SessionLocal()
    try:
        # Ищем задачи по названию (регистронезависимо)
        tasks = (
            db.query(Task).filter(Task.name.ilike(f"%{query}%")).limit(5).all()
        )

        if not tasks:
            await message.answer(f"По запросу «{query}» ничего не найдено.")
            return

        response_text = f"🔍 Результаты поиска по запросу «{query}»:\n\n"
        for t in tasks:
            response_text += (
                f"📌 {t.name}\n"
                f"   Контест: {t.contest_id}, Задача: {t.index}\n"
                f"   Сложность: {t.difficulty}, Решений: {t.solved_count}\n\n"
            )

        await message.answer(response_text)
    finally:
        db.close()
