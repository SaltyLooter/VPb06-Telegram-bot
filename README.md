# Telegram-бот для задач команды

Бот сохраняет задачи в SQLite и умеет выгружать их в CSV.

## Команды

- `/start` — приветствие
- `/add` — добавить задачу
- `/list` — показать все задачи
- `/list_csv` — выгрузить задачи в CSV

## Запуск

1. Создайте бота у [@BotFather](https://t.me/BotFather) и скопируйте токен.
2. Создайте виртуальное окружение и установите зависимости:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

3. Создайте файл `.env` по образцу `.env.example` и вставьте токен:

```bash
BOT_TOKEN=ваш_токен
```

4. Запустите бота:

```bash
python3 main.py
```

База `tasks.db` создаётся сама и сохраняет задачи после перезапуска.
