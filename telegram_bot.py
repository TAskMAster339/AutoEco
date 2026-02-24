#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "pandas",
#     "requests",
#     "python-dotenv",
#     "openpyxl",
#     "python-telegram-bot>=21.0",
# ]
# ///
"""Telegram bot for AutoEco receipt processing."""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from logger import setup_logger
from main import main as process_receipt

# Load environment variables
load_dotenv()

# Get Telegram bot token from environment
TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
if not TELEGRAM_TOKEN:
    print("Error: TELEGRAM_BOT_TOKEN not found in .env file")
    sys.exit(1)

# Initialize logger
logger = setup_logger("telegram_bot", log_file=Path("logs/telegram_bot.log"))


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send a message when the command /start is issued."""
    welcome_message = """
🧾 *AutoEco Receipt Bot*

Привет! Я помогу вам обработать чеки.

📋 *Как пользоваться:*
1. Отправьте мне QR-код чека (строку)
2. Я обработаю чек и добавлю в базу данных
3. Получите подтверждение о успешной обработке

🔧 *Команды:*
/start - Показать это сообщение
/help - Помощь
/format - Изменить формат вывода (detailed/simple)
/status - Статус базы данных

💡 *Пример QR-кода:*
`t=20260224T1554&s=435.96&fn=7386440800034399&i=21016&fp=2305794663&n=1`

Просто отправьте строку с QR-кодом, и я начну обработку!
    """
    await update.message.reply_text(welcome_message, parse_mode="Markdown")
    logger.info("User %s started the bot", update.effective_user.id)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send a message when the command /help is issued."""
    help_text = """
📚 *Помощь*

*Отправка чека:*
Просто отправьте QR-код чека текстом в чат.

*Формат QR-кода:*
`t=YYYYMMDDTHHMM&s=СУММА&fn=ФН&i=ФД&fp=ФП&n=ТИП`

*Форматы вывода:*
- *detailed* (по умолчанию): Дата, Магазин, Товар, Цена, Количество, Сумма, НДС
- *simple*: Дата, Магазин, Товар, Доход, Расход

*Команды:*
/format detailed - Установить детальный формат
/format simple - Установить упрощенный формат
/status - Посмотреть статистику
    """
    await update.message.reply_text(help_text, parse_mode="Markdown")


async def format_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Change output format."""
    if not context.args:
        current_format = context.user_data.get("format", "detailed")
        await update.message.reply_text(
            f"Текущий формат: *{current_format}*\n\n"
            "Использование:\n"
            "/format detailed - Полный формат\n"
            "/format simple - Упрощенный формат",
            parse_mode="Markdown",
        )
        return

    format_type = context.args[0].lower()
    if format_type not in ["detailed", "simple"]:
        await update.message.reply_text(
            "❌ Неверный формат. Используйте: detailed или simple",
        )
        return

    context.user_data["format"] = format_type
    await update.message.reply_text(
        f"✅ Формат изменен на: *{format_type}*",
        parse_mode="Markdown",
    )
    logger.info("User %s changed format to %s", update.effective_user.id, format_type)


async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show database status."""
    try:
        import pandas as pd

        csv_path = Path("output/receipts.csv")
        if csv_path.exists():
            df = pd.read_csv(csv_path, encoding="utf-8-sig")
            total_items = len(df)

            # Get unique dates count
            if "Дата и время" in df.columns:
                unique_dates = df["Дата и время"].nunique()
            else:
                unique_dates = "N/A"

            status_text = f"""
📊 *Статистика базы данных*

📦 Всего записей: *{total_items}*
📅 Уникальных дат: *{unique_dates}*
📁 Файл: `{csv_path}`

Формат: *{context.user_data.get("format", "detailed")}*
            """
            await update.message.reply_text(status_text, parse_mode="Markdown")
        else:
            await update.message.reply_text(
                "📭 База данных пуста. Обработайте первый чек!",
            )
    except Exception as e:
        logger.error("Error getting status: %s", e)
        await update.message.reply_text(f"❌ Ошибка получения статистики: {e}")


async def process_receipt_message(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Process receipt QR code from message."""
    qraw = update.message.text.strip()

    # Basic validation
    if len(qraw) < 10 or "=" not in qraw:
        await update.message.reply_text(
            "❌ Это не похоже на QR-код чека.\n\n"
            "Пример правильного формата:\n"
            "`t=20260224T1554&s=435.96&fn=7386440800034399&i=21016&fp=2305794663&n=1`",
            parse_mode="Markdown",
        )
        return

    # Send processing message
    processing_msg = await update.message.reply_text("⏳ Обрабатываю чек...")
    try:
        # Get format from user data or use default
        format_type = context.user_data.get("format", "detailed")

        logger.info(
            "Processing receipt for user %s (format: %s)",
            update.effective_user.id,
            format_type,
        )

        # Process the receipt using process_receipt function
        df = process_receipt(qraw, format_type)

        # Send success message
        success_text = f"""
✅ *Чек успешно обработан!*

📊 Добавлено записей: *{len(df)}*
💾 Формат: *{format_type}*
📁 Сохранено в: `output/receipts.csv` и `output/receipts.xlsx`

Используйте /status для просмотра статистики.
        """
        await processing_msg.edit_text(success_text, parse_mode="Markdown")
        logger.info(
            "Receipt processed successfully for user %s", update.effective_user.id
        )

    except Exception as e:
        error_text = f"❌ *Ошибка обработки чека:*\n\n`{e!s}`"
        await processing_msg.edit_text(error_text, parse_mode="Markdown")
        logger.error(
            "Error processing receipt for user %s: %s", update.effective_user.id, e
        )


async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Log errors caused by updates."""
    logger.error("Update %s caused error %s", update, context.error)
    if update and update.message:
        await update.message.reply_text(
            "❌ Произошла ошибка при обработке запроса. Попробуйте позже.",
        )


def main() -> None:
    """Start the bot."""
    logger.info("Starting Telegram bot...")

    # Create the Application
    application = Application.builder().token(TELEGRAM_TOKEN).build()

    # Register command handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("format", format_command))
    application.add_handler(CommandHandler("status", status_command))

    # Register message handler for QR codes
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, process_receipt_message),
    )

    # Register error handler
    application.add_error_handler(error_handler)

    # Start the bot
    logger.info("Bot started successfully. Press Ctrl+C to stop.")
    print("🤖 AutoEco Telegram Bot started!")
    print("📱 Send QR codes to your bot to process receipts.")
    print("⏹️  Press Ctrl+C to stop the bot.")

    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
