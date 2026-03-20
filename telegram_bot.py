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
from telegram import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Update,
    WebAppInfo,
)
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

# ─────────────────────────────────────────────
# Конфигурация
# ─────────────────────────────────────────────

TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
if not TELEGRAM_TOKEN:
    print("Error: TELEGRAM_BOT_TOKEN not found in .env file")
    sys.exit(1)

# URL вашего Mini App (см. раздел "Деплой Mini App" в README)
# Вариант 1 (prod): укажите HTTPS-адрес вашего хостинга
# Вариант 2 (dev): ngrok / localhost.run туннель
WEBAPP_URL = os.getenv("WEBAPP_URL", "")

logger = setup_logger("telegram_bot", log_file=Path("logs/telegram_bot.log"))


# ─────────────────────────────────────────────
# Команды
# ─────────────────────────────────────────────


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send a message when the command /start is issued."""
    keyboard = _build_main_keyboard()
    welcome_message = (
        "🧾 *AutoEco Receipt Bot*\n\n"
        "Привет! Я помогу вам обработать чеки.\n\n"
        "📋 *Как пользоваться:*\n"
        "1. Нажмите *«📷 Сканировать QR»* — откроется сканер прямо в Telegram\n"
        "2. Наведите камеру на QR-код чека\n"
        "3. Нажмите *«Отправить в бот»* — чек обработается автоматически\n\n"
        "Или просто отправьте qraw-строку текстом.\n\n"
        "🔧 *Команды:*\n"
        "/scan — открыть сканер QR\n"
        "/format — изменить формат вывода\n"
        "/status — статистика базы данных\n"
        "/help — справка"
    )
    await update.message.reply_text(
        welcome_message,
        parse_mode="Markdown",
        reply_markup=keyboard,
    )
    logger.info("User %s started the bot", update.effective_user.id)


async def scan_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Open QR scanner Mini App."""
    if not WEBAPP_URL:
        await update.message.reply_text(
            "⚠️ *Mini App не настроен*\n\n"
            "Установите `WEBAPP_URL` в `.env` файле.\n"
            "Подробнее: см. README раздел «Деплой Mini App».",
            parse_mode="Markdown",
        )
        return

    keyboard = InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    text="📷 Открыть сканер QR",
                    web_app=WebAppInfo(url=WEBAPP_URL),
                ),
            ],
        ],
    )
    await update.message.reply_text(
        "📷 *Сканер QR-кодов*\n\nНажмите кнопку ниже, чтобы открыть сканер:",
        parse_mode="Markdown",
        reply_markup=keyboard,
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send a message when the command /help is issued."""
    help_text = (
        "📚 *Помощь*\n\n"
        "*Способы добавить чек:*\n"
        "• Нажмите кнопку *«📷 Сканировать QR»*\n"
        "• Или отправьте qraw-строку текстом\n\n"
        "*Формат qraw:*\n"
        "`t=YYYYMMDDTHHMM&s=СУММА&fn=ФН&i=ФД&fp=ФП&n=ТИП`\n\n"
        "*Форматы вывода:*\n"
        "• *simple* (по умолчанию): Дата, Магазин, Товар, Доход, Расход\n"
        "• *detailed*: Дата, Магазин, Товар, Цена, Количество, Сумма, НДС\n\n"
        "*Команды:*\n"
        "/scan — сканер QR\n"
        "/format simple — упрощенный формат\n"
        "/format detailed — детальный формат\n"
        "/status — статистика"
    )
    await update.message.reply_text(help_text, parse_mode="Markdown")


async def format_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Change output format."""
    if not context.args:
        current_format = context.user_data.get("format", "simple")
        await update.message.reply_text(
            f"Текущий формат: *{current_format}*\n\n"
            "Использование:\n"
            "/format detailed — Полный формат\n"
            "/format simple — Упрощенный формат",
            parse_mode="Markdown",
        )
        return

    format_type = context.args[0].lower()
    if format_type not in ["detailed", "simple"]:
        await update.message.reply_text(
            "❌ Неверный формат. Используйте: `detailed` или `simple`",
            parse_mode="Markdown",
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
            unique_dates = (
                df["Дата и время"].nunique() if "Дата и время" in df.columns else "N/A"
            )
            status_text = (
                "📊 *Статистика базы данных*\n\n"
                f"📦 Всего записей: *{total_items}*\n"
                f"📅 Уникальных дат: *{unique_dates}*\n"
                f"📁 Файл: `{csv_path}`\n\n"
                f"Формат: *{context.user_data.get('format', 'simple')}*"
            )
            await update.message.reply_text(status_text, parse_mode="Markdown")
        else:
            await update.message.reply_text(
                "📭 База данных пуста. Обработайте первый чек!",
            )
    except Exception as e:
        logger.error("Error getting status: %s", e)
        await update.message.reply_text(f"❌ Ошибка получения статистики: {e}")


# ─────────────────────────────────────────────
# Обработка чеков
# ─────────────────────────────────────────────


async def handle_webapp_data(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Handle QR code data sent from Mini App via WebApp.sendData()."""
    qraw = update.message.web_app_data.data.strip()
    logger.info(
        "Received WebApp data from user %s: %s",
        update.effective_user.id,
        qraw[:50],
    )
    await _process_qraw(update, context, qraw, source="📷 Mini App")


async def process_receipt_message(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Process receipt QR code sent as plain text."""
    qraw = update.message.text.strip()

    if len(qraw) < 10 or "=" not in qraw:
        await update.message.reply_text(
            "❌ Это не похоже на QR-код чека.\n\n"
            "Пример правильного формата:\n"
            "`t=20260224T1554&s=435.96&fn=7386440800034399&i=21016&fp=2305794663&n=1`\n\n"
            "Или воспользуйтесь сканером: /scan",
            parse_mode="Markdown",
        )
        return

    await _process_qraw(update, context, qraw, source="✏️ Текст")


async def _process_qraw(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    qraw: str,
    source: str = "",
) -> None:
    """Core receipt processing logic — shared by text and Mini App handlers."""
    processing_msg = await update.message.reply_text("⏳ Обрабатываю чек...")

    try:
        format_type = context.user_data.get("format", "simple")
        logger.info(
            "Processing receipt for user %s (format: %s, source: %s)",
            update.effective_user.id,
            format_type,
            source,
        )

        df = process_receipt(qraw, format_type)

        success_text = (
            "✅ *Чек успешно обработан!*\n\n"
            f"📊 Добавлено записей: *{len(df)}*\n"
            f"💾 Формат: *{format_type}*\n"
            f"📥 Источник: {source}\n"
            "📁 Сохранено в: `output/receipts.csv` и `output/receipts.xlsx`\n\n"
            "Используйте /status для просмотра статистики."
        )
        await processing_msg.edit_text(success_text, parse_mode="Markdown")
        logger.info(
            "Receipt processed successfully for user %s",
            update.effective_user.id,
        )

    except Exception as e:
        error_text = f"❌ *Ошибка обработки чека:*\n\n`{e!s}`"
        await processing_msg.edit_text(error_text, parse_mode="Markdown")
        logger.error(
            "Error processing receipt for user %s: %s",
            update.effective_user.id,
            e,
        )


# ─────────────────────────────────────────────
# Вспомогательные функции
# ─────────────────────────────────────────────


def _build_main_keyboard() -> InlineKeyboardMarkup | None:
    """Build main inline keyboard with scanner button (if WEBAPP_URL is set)."""
    if not WEBAPP_URL:
        return None
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    text="📷 Сканировать QR",
                    web_app=WebAppInfo(url=WEBAPP_URL),
                ),
            ],
        ],
    )


async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Log errors caused by updates."""
    logger.error("Update %s caused error %s", update, context.error)
    if update and update.message:
        await update.message.reply_text(
            "❌ Произошла ошибка при обработке запроса. Попробуйте позже.",
        )


# ─────────────────────────────────────────────
# Точка входа
# ─────────────────────────────────────────────


def main() -> None:
    """Start the bot."""
    logger.info("Starting Telegram bot...")

    if not WEBAPP_URL:
        logger.warning(
            "WEBAPP_URL not set — Mini App scanner button will be unavailable.",
        )
        print("⚠️  WEBAPP_URL not set in .env — QR scanner Mini App disabled.")

    application = Application.builder().token(TELEGRAM_TOKEN).build()

    # Команды
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("format", format_command))
    application.add_handler(CommandHandler("status", status_command))
    application.add_handler(CommandHandler("scan", scan_command))

    # WebApp данные от Mini App (приоритет выше, чем текстовые сообщения)
    application.add_handler(
        MessageHandler(filters.StatusUpdate.WEB_APP_DATA, handle_webapp_data),
    )

    # Обычный текст — qraw вручную
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, process_receipt_message),
    )

    application.add_error_handler(error_handler)

    logger.info("Bot started successfully. Press Ctrl+C to stop.")
    print("🤖 AutoEco Telegram Bot started!")
    print("📱 Send QR codes to your bot to process receipts.")
    print("⏹️  Press Ctrl+C to stop the bot.")

    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
