"""Настройки бота: токен читается из файла .env, а не из кода."""

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

# Токен выдаёт BotFather. В репозиторий его класть нельзя.
BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()

# Файл базы SQLite лежит рядом с проектом и переживает перезапуск бота.
DB_PATH = BASE_DIR / "tasks.db"

# CSV собирается во временный файл и отправляется пользователю командой /list_csv.
CSV_PATH = BASE_DIR / "tasks.csv"
