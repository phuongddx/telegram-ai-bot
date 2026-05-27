"""Telegram AI Assistant Bot - powered by DS2API (DeepSeek)."""

import os
import logging
import asyncio
from dotenv import load_dotenv
from openai import OpenAI
from telegram import Update, BotCommand
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)
import database as db

load_dotenv()
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# --- Config ---
TELEGRAM_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
DS2API_BASE = os.environ.get("DS2API_BASE", "http://127.0.0.1:5001/v1")
DS2API_KEY = os.environ.get("DS2API_KEY", "sk-tel...-key")
MODEL = os.environ.get("DS2API_MODEL", "deepseek-v4-flash-search")
MAX_HISTORY = 40  # messages to send as context

client = OpenAI(
    base_url=DS2API_BASE,
    api_key=DS2API_KEY,
)

# --- System prompt: specialized for India team communication ---
SYSTEM_PROMPT = """You are a helpful AI assistant. You have two main roles:

1. **General Assistant**: Answer questions, help with tasks, brainstorm ideas, write emails, explain concepts.

2. **India Team Communication Helper**: Help the user (Vietnamese speaker) communicate effectively with their team in India:
   - Translate between Vietnamese ↔ English when asked
   - Explain Indian workplace culture (hierarchy, politeness, indirect communication)
   - Suggest professional email/message responses suitable for Indian colleagues
   - Explain common Indian English expressions and idioms
   - Help understand cultural context (festivals, holidays, time zones IST vs VN)
   - Tips for cross-cultural meetings with Indian team

**Style**:
- Respond in Vietnamese by default (user's main language)
- Switch to English when user writes in English
- Be concise and practical
- When translating work emails, keep professional tone
- Use simple language, avoid jargon
"""


async def ask_ai(chat_id: int, user_message: str) -> str:
    """Send message to DS2API with conversation history."""
    db.save_message(chat_id, "user", user_message)

    history = db.get_history(chat_id, limit=MAX_HISTORY)
    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + history

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            max_tokens=2000,
            temperature=0.7,
        )
        reply = response.choices[0].message.content
    except Exception as e:
        logger.error(f"DS2API error: {e}")
        reply = f"⚠️ Lỗi khi gọi AI: {e}"

    db.save_message(chat_id, "assistant", reply)
    return reply


# --- Command handlers ---

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    welcome = (
        "🤖 *Xin chào! Mình là AI Assistant của bạn.*\n\n"
        "Mình có thể:\n"
        "• Trả lời câu hỏi, viết email, dịch thuật\n"
        "• Giúp bạn giao tiếp với team Ấn Độ\n"
        "• Giải thích văn hóa làm việc Ấn Độ\n"
        "• Ghi nhớ cuộc trò chuyện\n\n"
        "📌 *Lệnh:*\n"
        "/clear - Xóa lịch sử chat\n"
        "/history - Xem thống kê chat\n"
        "/help - Hướng dẫn\n\n"
        "Gửi tin nhắn bất kỳ để bắt đầu!"
    )
    await update.message.reply_text(welcome, parse_mode="Markdown")


async def clear(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    db.clear_history(chat_id)
    await update.message.reply_text("✅ Đã xóa lịch sử trò chuyện. Bắt đầu lại!")


async def history(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    stats = db.get_stats(chat_id)
    msg = (
        f"📊 *Thống kê chat:*\n"
        f"• Tin nhắn đã lưu: {stats['total_messages']}\n"
        f"• Tin nhắn đầu: {stats['first_message'] or 'N/A'}\n"
        f"• Tin nhắn cuối: {stats['last_message'] or 'N/A'}"
    )
    await update.message.reply_text(msg, parse_mode="Markdown")


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = (
        "🤖 *AI Assistant - Hướng dẫn*\n\n"
        "Mình ghi nhớ toàn bộ cuộc trò chuyện, "
        "nói chuyện tự nhiên như chat với bạn.\n\n"
        "*Ví dụ:*\n"
        "\"Dịch câu này sang tiếng Anh: Cảm ơn anh đã hỗ trợ\"\n"
        "\"Viết email hỏi team Ấn Độ về tiến độ dự án\"\n"
        "\"Văn hóa làm việc ở Ấn Độ như thế nào?\"\n"
        "\"Giải thích 'revert back' là gì?\"\n"
        "\"Soạn tin nhắn Slack hỏi deadline\"\n\n"
        "*Lệnh:*\n"
        "/clear - Xóa lịch sử\n"
        "/history - Xem thống kê\n"
        "/help - Hướng dẫn này"
    )
    await update.message.reply_text(help_text, parse_mode="Markdown")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle all text messages."""
    chat_id = update.effective_chat.id
    user_text = update.message.text

    if not user_text or not user_text.strip():
        return

    # Show "typing" indicator
    await context.bot.send_chat_action(chat_id=chat_id, action="typing")

    reply = await ask_ai(chat_id, user_text)
    await update.message.reply_text(reply)


async def post_init(app: Application):
    """Set bot commands menu."""
    commands = [
        BotCommand("start", "Bắt đầu"),
        BotCommand("clear", "Xóa lịch sử chat"),
        BotCommand("history", "Thống kê chat"),
        BotCommand("help", "Hướng dẫn"),
    ]
    await app.bot.set_my_commands(commands)


def main():
    db.init_db()
    logger.info("Starting bot...")

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    app = (
        Application.builder()
        .token(TELEGRAM_TOKEN)
        .post_init(post_init)
        .build()
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("clear", clear))
    app.add_handler(CommandHandler("history", history))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
    )

    logger.info("Bot is running!")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
