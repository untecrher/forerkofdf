# Telegram ChatGPT-like Bot

Готовый Telegram-бот в стиле ChatGPT с твоим интерфейсом.

## 1) Установка

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 2) Настройка

Открой `bot.py` и вставь токен от BotFather:

```python
TELEGRAM_BOT_TOKEN = "PASTE_BOTFATHER_TOKEN_HERE"
```

Больше ничего менять не нужно.

## 3) Запуск

```bash
python bot.py
```

## Команды

- `/start` — приветствие
- `/help` — помощь
- `/new` — очистка истории диалога

## Примечание

По умолчанию используется бесплатный OpenAI-совместимый endpoint `https://api.g4f.dev/v1`.
Если когда-нибудь захочешь стабильный коммерческий endpoint (например OpenAI), просто замени:

- `OPENAI_BASE_URL`
- `OPENAI_MODEL`
- (опционально) `OPENAI_API_KEY` через переменные окружения
