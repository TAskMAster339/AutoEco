# Telegram Bot для AutoEco

## 🤖 Описание

Telegram бот позволяет обрабатывать чеки прямо из мессенджера. Отправьте боту QR-код чека, и он автоматически обработает его и добавит в базу данных.

## 🚀 Быстрый старт

### 1. Создание бота в Telegram

1. Откройте Telegram и найдите [@BotFather](https://t.me/botfather)
2. Отправьте команду `/newbot`
3. Следуйте инструкциям: задайте имя и username бота
4. Скопируйте токен, который выдаст BotFather

### 2. Настройка

Добавьте токен в файл `.env`:

```env
TELEGRAM_BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
```

### 3. Запуск бота

#### Способ 1: Через uv run (рекомендуется)

```bash
uv run telegram_bot.py
```

#### Способ 2: Через команду

```bash
# Установить зависимости
uv sync

# Запустить бота
uv run autoeco-bot
```

#### Способ 3: Прямой запуск (Linux/WSL/MacOS)

```bash
chmod +x telegram_bot.py
./telegram_bot.py
```

## 📱 Использование

### Команды бота

- `/start` - Приветственное сообщение и инструкции
- `/help` - Справка по использованию
- `/format detailed` - Установить детальный формат (по умолчанию)
- `/format simple` - Установить упрощенный формат (доход/расход)
- `/status` - Показать статистику базы данных

### Отправка чека

Просто отправьте QR-код чека текстом в чат:

```
t=20260224T1554&s=435.96&fn=7386440800034399&i=21016&fp=2305794663&n=1
```

Бот:
1. ⏳ Отправит сообщение "Обрабатываю чек..."
2. 📥 Скачает данные чека через API
3. 💾 Добавит в базу данных
4. ✅ Отправит подтверждение с количеством добавленных записей

## 🎯 Форматы вывода

### Detailed (детальный)
Каждая строка содержит:
- Дата и время
- Магазин
- Товар
- Цена
- Количество
- Итоговая сумма
- НДС

### Simple (упрощенный)
Каждая строка содержит:
- Дата и время
- Магазин
- Товар
- Доход (всегда 0)
- Расход (= итоговая сумма)

Переключение формата:
```
/format simple
```

## 📊 Примеры использования

### Пример 1: Базовая работа

```
Вы: /start
Бот: 🧾 AutoEco Receipt Bot
     Привет! Я помогу вам обработать чеки...

Вы: t=20260224T1554&s=435.96&fn=7386440800034399&i=21016&fp=2305794663&n=1
Бот: ⏳ Обрабатываю чек...
     ✅ Чек успешно обработан!
     📊 Добавлено записей: 15
     💾 Формат: detailed
```

### Пример 2: Смена формата

```
Вы: /format simple
Бот: ✅ Формат изменен на: simple

Вы: t=20260224T1554&s=435.96&fn=7386440800034399&i=21016&fp=2305794663&n=1
Бот: ✅ Чек успешно обработан!
     💾 Формат: simple
```

### Пример 3: Проверка статистики

```
Вы: /status
Бот: 📊 Статистика базы данных
     📦 Всего записей: 250
     📅 Уникальных дат: 15
     📁 Файл: output/receipts.csv
     Формат: detailed
```

## 🛠️ Технические детали

### Структура проекта

```
AutoEco/
├── telegram_bot.py      # Telegram бот
├── main.py              # Основная логика обработки
├── parser.py            # Парсинг JSON
├── logger.py            # Логирование
├── .env                 # Конфигурация (токены)
├── logs/
│   └── telegram_bot.log # Логи бота
└── output/
    ├── receipts.csv     # База данных CSV
    └── receipts.xlsx    # База данных Excel
```

### Логирование

Все действия бота логируются в `logs/telegram_bot.log`:

```
2026-02-24 15:30:00 - telegram_bot - INFO - User 123456789 started the bot
2026-02-24 15:31:15 - telegram_bot - INFO - Processing receipt for user 123456789 (format: detailed)
2026-02-24 15:31:20 - telegram_bot - INFO - Receipt processed successfully for user 123456789
```

### Безопасность

- ✅ Токен хранится в `.env` файле (не в коде)
- ✅ Валидация входных данных
- ✅ Обработка ошибок
- ✅ Логирование всех действий

## 🔧 Настройка для продакшена

### Systemd сервис (Linux)

Создайте файл `/etc/systemd/system/autoeco-bot.service`:

```ini
[Unit]
Description=AutoEco Telegram Bot
After=network.target

[Service]
Type=simple
User=your_user
WorkingDirectory=/path/to/AutoEco
ExecStart=/usr/local/bin/uv run telegram_bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Запуск:
```bash
sudo systemctl enable autoeco-bot
sudo systemctl start autoeco-bot
sudo systemctl status autoeco-bot
```

### Docker (опционально)

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY . .

RUN pip install uv && uv sync

CMD ["uv", "run", "telegram_bot.py"]
```

## ❓ FAQ

**Q: Бот не отвечает**  
A: Проверьте, что токен правильно указан в `.env` и бот запущен

**Q: Ошибка при обработке чека**  
A: Убедитесь, что API_TOKEN для проверки чеков тоже указан в `.env`

**Q: Можно ли использовать несколько ботов?**  
A: Да, создайте разные токены и запустите несколько экземпляров

**Q: Где хранятся данные?**  
A: В `output/receipts.csv` и `output/receipts.xlsx` (общие для CLI и бота)

## 📝 Лицензия

MIT
