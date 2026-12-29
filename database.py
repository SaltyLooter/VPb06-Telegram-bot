"""Работа с SQLite: хранение задач и выгрузка в CSV."""

import csv
import sqlite3
from datetime import datetime
from zoneinfo import ZoneInfo

from config import CSV_PATH, DB_PATH

# В уроке время должно быть московским, а не UTC.
MOSCOW = ZoneInfo("Europe/Moscow")


class Database:
    """Класс открывает базу и создаёт таблицу tasks при первом запуске."""

    def __init__(self, path=DB_PATH):
        self.path = path
        self._create_table()

    def _connect(self):
        """Открывает соединение с файлом базы."""
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        return connection

    def _create_table(self):
        """Создаёт таблицу tasks, если её ещё нет."""
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    text TEXT NOT NULL,
                    user TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )

    def add_task(self, text, user):
        """Сохраняет новую задачу и возвращает её номер."""
        created_at = datetime.now(MOSCOW).strftime("%Y-%m-%d %H:%M:%S")
        with self._connect() as connection:
            cursor = connection.execute(
                "INSERT INTO tasks (text, user, created_at) VALUES (?, ?, ?)",
                (text, user, created_at),
            )
            return cursor.lastrowid

    def get_tasks(self):
        """Возвращает все задачи в порядке добавления."""
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT id, text, user, created_at FROM tasks ORDER BY id ASC"
            ).fetchall()
        return [dict(row) for row in rows]

    def export_csv(self, path=CSV_PATH):
        """Выгружает задачи в CSV. Колонки «Статус» и «Категория» нужны для работы в Excel."""
        tasks = self.get_tasks()
        # utf-8-sig нужен, чтобы Excel и LibreOffice правильно открыли русские буквы.
        with open(path, "w", encoding="utf-8-sig", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(
                ["id", "text", "user", "created_at", "Статус", "Категория"]
            )
            for task in tasks:
                writer.writerow(
                    [
                        task["id"],
                        task["text"],
                        task["user"],
                        task["created_at"],
                        "новое",
                        "общее",
                    ]
                )
        return path
