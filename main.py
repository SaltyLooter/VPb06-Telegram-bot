"""Telegram-бот для хранения задач команды.

Команды:
/start — приветствие;
/add — добавить задачу;
/list — показать все задачи;
/list_csv — выгрузить задачи в CSV и отправить файл.
"""

import asyncio
import logging

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import FSInputFile, Message

from config import BOT_TOKEN
from database import Database

logging.basicConfig(level=logging.INFO)

db = Database()
dp = Dispatcher()


class AddTask(StatesGroup):
    """Состояние, в котором бот ждёт текст задачи после команды /add."""

    waiting_text = State()


def user_label(message: Message) -> str:
    """Собирает понятное имя автора задачи для поля user."""
    user = message.from_user
    if user is None:
        return "unknown"
    if user.username:
        return f"@{user.username}"
    return user.full_name


async def save_task(message: Message, text: str) -> None:
    """Проверяет текст, сохраняет задачу и отвечает пользователю."""
    text = text.strip()
    if not text:
        await message.answer("Текст задачи пустой. Напишите задачу ещё раз.")
        return
    task_id = db.add_task(text, user_label(message))
    await message.answer(f"Задача #{task_id} сохранена: {text}")


@dp.message(CommandStart())
async def cmd_start(message: Message) -> None:
    """Приветствует пользователя и коротко показывает команды."""
    await message.answer(
        "Привет! Я бот для задач команды.\n\n"
        "/add — добавить задачу\n"
        "/list — показать все задачи\n"
        "/list_csv — выгрузить задачи в CSV"
    )


@dp.message(Command("add"))
async def cmd_add(message: Message, command: CommandObject, state: FSMContext) -> None:
    """Добавляет задачу из той же команды или просит прислать текст следующим сообщением."""
    if command.args:
        await save_task(message, command.args)
        return
    await state.set_state(AddTask.waiting_text)
    await message.answer("Напишите текст задачи одним сообщением.")


@dp.message(AddTask.waiting_text, F.text, ~F.text.startswith("/"))
async def add_task_text(message: Message, state: FSMContext) -> None:
    """Принимает текст задачи после команды /add."""
    await save_task(message, message.text or "")
    await state.clear()


@dp.message(Command("list"))
async def cmd_list(message: Message) -> None:
    """Показывает все задачи в порядке добавления."""
    tasks = db.get_tasks()
    if not tasks:
        await message.answer("Список задач пока пуст.")
        return
    lines = ["Список задач:"]
    for task in tasks:
        lines.append(
            f"{task['id']}. {task['text']} — {task['user']}, {task['created_at']}"
        )
    await message.answer("\n".join(lines))


@dp.message(Command("list_csv"))
async def cmd_list_csv(message: Message) -> None:
    """Создаёт CSV-файл и отправляет его пользователю."""
    tasks = db.get_tasks()
    if not tasks:
        await message.answer("Выгружать нечего: список задач пуст.")
        return
    csv_path = db.export_csv()
    await message.answer_document(
        FSInputFile(csv_path, filename="tasks.csv"),
        caption="Задачи выгружены в CSV. Файл открывается в Excel и LibreOffice.",
    )


async def main() -> None:
    """Запускает бота и ждёт сообщения из Telegram."""
    if not BOT_TOKEN:
        raise SystemExit(
            "Не найден BOT_TOKEN. Создайте файл .env и запишите туда токен от BotFather."
        )
    bot = Bot(BOT_TOKEN)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
