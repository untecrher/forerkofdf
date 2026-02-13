import asyncio
import logging
import os
from collections import defaultdict
from typing import DefaultDict, List

from openai import AsyncOpenAI
from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

# ==============================
# ЗАМЕНИ ТОЛЬКО ЭТОТ ТОКЕН
# ==============================
TELEGRAM_BOT_TOKEN = "PASTE_BOTFATHER_TOKEN_HERE"

# Бесплатный OpenAI-совместимый endpoint (без отдельного API-ключа).
# Если захочешь другой провайдер, просто поменяй base_url/model.
OPENAI_BASE_URL = "https://api.g4f.dev/v1"
OPENAI_MODEL = "gpt-4o-mini"

SYSTEM_PROMPT = (
    "Ты дружелюбный русскоязычный ассистент в Telegram. "
    "Отвечай понятно, структурно и по делу."
)

MAX_HISTORY = 12

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

# История диалога отдельно для каждого чата
chat_memory: DefaultDict[int, List[dict]] = defaultdict(list)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Привет! Я бот-ассистент в стиле ChatGPT.\n"
        "Просто напиши сообщение, и я отвечу.\n\n"
        "Команды:\n"
        "/new — очистить историю диалога\n"
        "/help — подсказка"
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Я умею поддерживать контекст разговора.\n"
        "Если хочешь начать заново — используй /new"
    )


async def new_chat(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    chat_memory[chat_id].clear()
    await update.message.reply_text("История очищена. Начинаем новый диалог ✨")


async def ask_llm(chat_id: int, user_text: str) -> str:
    history = chat_memory[chat_id]
    history.append({"role": "user", "content": user_text})

    # Ограничиваем историю, чтобы не раздувать контекст
    if len(history) > MAX_HISTORY:
        history[:] = history[-MAX_HISTORY:]

    client = AsyncOpenAI(base_url=OPENAI_BASE_URL, api_key=os.getenv("OPENAI_API_KEY", "not-needed"))

    messages = [{"role": "system", "content": SYSTEM_PROMPT}, *history]

    response = await client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=messages,
        temperature=0.7,
    )

    answer = (response.choices[0].message.content or "").strip()
    history.append({"role": "assistant", "content": answer})

    # Снова ограничим после ответа
    if len(history) > MAX_HISTORY:
        history[:] = history[-MAX_HISTORY:]

    return answer or "Извини, не удалось сгенерировать ответ."


async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.message.text:
        return

    chat_id = update.effective_chat.id
    user_text = update.message.text.strip()

    if not user_text:
        return

    await context.bot.send_chat_action(chat_id=chat_id, action=ChatAction.TYPING)

    try:
        answer = await ask_llm(chat_id, user_text)
        await update.message.reply_text(answer)
    except Exception as exc:
        logger.exception("LLM error: %s", exc)
        await update.message.reply_text(
            "⚠️ Временная ошибка при обращении к модели. Попробуй ещё раз через пару секунд."
        )


def validate_token() -> None:
    if TELEGRAM_BOT_TOKEN == "PASTE_BOTFATHER_TOKEN_HERE":
        raise RuntimeError(
            "Вставь токен от BotFather в переменную TELEGRAM_BOT_TOKEN в файле bot.py"
        )


async def main() -> None:
    validate_token()

    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("new", new_chat))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_message))

    await application.initialize()
    await application.start()
    await application.updater.start_polling(drop_pending_updates=True)

    logger.info("Бот запущен")
    try:
        while True:
            await asyncio.sleep(3600)
    finally:
        await application.updater.stop()
        await application.stop()
        await application.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
