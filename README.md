# AutoEco

Приложение для работы с чеками: загрузка через API и анализ данных.

## 🚀 Возможности

- ✅ **CLI** - обработка чеков из командной строки
- ✅ **Telegram Bot** - обработка чеков через мессенджер
- ✅ **Два формата вывода** - детальный и упрощенный (доход/расход)
- ✅ **Автоматическое сохранение** - CSV и Excel одновременно
- ✅ **Инкрементальное добавление** - новые чеки добавляются к существующей базе
- ✅ **Логирование** - все операции записываются в лог
- ✅ **Standalone скрипты** - работают с `uv run` без установки

## 📋 Быстрый старт

### 1. Установка

```bash
git clone <repository-url>
cd AutoEco
uv sync
```

### 2. Настройка

Создайте `.env` файл:
```env
API_TOKEN=your_api_token_here
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here  # опционально
```

### 3. Использование

**CLI:**
```bash
uv run main.py "t=20260224T1554&s=435.96&fn=7386440800034399&i=21016&fp=2305794663&n=1"
```

**Telegram Bot:**
```bash
uv run telegram_bot.py
# Затем отправьте QR-код боту в Telegram
```

## 📚 Документация

- [README.md](README.md) - Основная документация
- [TELEGRAM_BOT.md](TELEGRAM_BOT.md) - Подробно о Telegram боте
- [EXAMPLES.md](EXAMPLES.md) - Примеры использования
- [USAGE.md](USAGE.md) - Руководство пользователя

---

## Установка

```bash
# Клонировать репозиторий
git clone <repository-url>
cd AutoEco

# Установить зависимости через uv
uv sync
```

> **Примечание**: `main.py` и `telegram_bot.py` являются standalone скриптами с встроенными метаданными зависимостей. Это означает, что `uv run main.py` или `uv run telegram_bot.py` автоматически установят необходимые пакеты при первом запуске, даже без `pyproject.toml`!

**Установка только для CLI (без Telegram бота):**
```bash
# Минимальная установка
pip install pandas requests python-dotenv openpyxl
```

**Установка с Telegram ботом:**
```bash
# Полная установка
uv sync
# или
pip install pandas requests python-dotenv openpyxl python-telegram-bot
```

## Настройка

Создайте файл `.env` в корне проекта:

```env
# API для проверки чеков
PROVERKA_URL=https://proverkacheka.com/api/v1/check/get
API_TOKEN=your_api_token_here

# Telegram Bot Token (получить у @BotFather) - опционально
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
```

**Как получить токены:**

1. **API_TOKEN** - токен для API проверки чеков
   - Зарегистрируйтесь на сайте proverkacheka.com
   - Получите API токен в личном кабинете

2. **TELEGRAM_BOT_TOKEN** (опционально, только для бота)
   - Откройте Telegram, найдите [@BotFather](https://t.me/botfather)
   - Отправьте `/newbot` и следуйте инструкциям
   - Скопируйте токен формата `1234567890:ABCdefGHIjklMNOpqrsTUVwxyz`

## Использование

### Запуск из командной строки

#### Вариант 1: Через uv run --script (рекомендуется)

```bash
# Один чек (формат по умолчанию - detailed)
uv run main.py "t=20260224T1554&s=435.96&fn=7386440800034399&i=21016&fp=2305794663&n=1"

# Несколько чеков через пробел
uv run main.py "qrcode1" "qrcode2" "qrcode3"

# Обработка чеков из файла
uv run main.py -p example_receipts.txt

# Использование упрощенного формата (Доход/Расход)
uv run main.py -f simple "qrcode_string"
uv run main.py --format simple -p receipts.txt

# Справка
uv run main.py -h
```

#### Вариант 2: Прямой запуск скрипта (Linux/WSL/MacOS)

```bash
# Сделать файл исполняемым (только один раз)
chmod +x main.py

# Запуск
./main.py "t=20260224T1554&s=435.96&fn=7386440800034399&i=21016&fp=2305794663&n=1"
./main.py -p example_receipts.txt
```

#### Вариант 3: Через команду autoeco (если установлено)

```bash
# Установить в режиме разработки
uv sync

# Использовать команду
uv run autoeco "t=20260224T1554&s=435.96&fn=7386440800034399&i=21016&fp=2305794663&n=1"
uv run autoeco -p example_receipts.txt
```

#### Вариант 4: Прямой запуск через Python

```bash
# Один чек
python main.py "t=20260224T1554&s=435.96&fn=7386440800034399&i=21016&fp=2305794663&n=1"

# Несколько чеков через пробел
python main.py "qrcode1" "qrcode2" "qrcode3"

# Обработка чеков из файла
python main.py -p receipts.txt
python main.py --path receipts.txt
```

#### Формат файла с QR-кодами

Создайте текстовый файл (например, `receipts.txt`) с одним QR-кодом на строку:

```
t=20260224T1554&s=435.96&fn=7386440800034399&i=21016&fp=2305794663&n=1
t=20260225T1200&s=123.45&fn=7386440800034399&i=21017&fp=2305794664&n=1
t=20260226T1530&s=678.90&fn=7386440800034399&i=21018&fp=2305794665&n=1
```

Затем запустите:
```bash
uv run autoeco -p receipts.txt
```

### 🤖 Telegram Bot (НОВОЕ!)

Обрабатывайте чеки прямо из Telegram! Подробнее: [TELEGRAM_BOT.md](TELEGRAM_BOT.md)

**Быстрый старт:**

```bash
# 1. Получите токен у @BotFather
# 2. Добавьте в .env:
#    TELEGRAM_BOT_TOKEN=your_token_here

# 3. Запустите бота
uv run telegram_bot.py

# Или через команду
uv run autoeco-bot
```

**Использование:**
- Отправьте QR-код чека боту
- Получите подтверждение обработки
- Используйте `/status` для статистики

---

### Программное использование

#### 1. Загрузка чеков через API

```python
from pathlib import Path
from main import main

# Загрузить чек
qraw = "your_qr_code_data"
token = "your_api_token"
data_path = Path("data")

result = main(qraw)
```

#### 2. Парсинг чеков в DataFrame

```python
from pathlib import Path
from parser import parse_receipts_to_dataframe, save_dataframe

# Загрузить все чеки из папки data/
df = parse_receipts_to_dataframe(Path("data"))

# Посмотреть результат
print(df.head())
print(df.info())

# Сохранить в CSV
save_dataframe(df, Path("output/receipts.csv"), format="csv")
```

Или запустить напрямую:

```bash
uv run python parser.py
```

## Структура DataFrame

Каждая строка = один товар из чека

| Колонка | Описание | Тип данных |
|---------|----------|------------|
| `Дата и время` | Дата и время покупки (формат: ДД.ММ.ГГГГ ЧЧ:ММ) | str |
| `Магазин` | ИНН пользователя | str |
| `Товар` | Название товара | str |
| `Цена` | Цена за единицу (в рублях) | float |
| `Количество` | Количество товара | float |
| `Итоговая сумма` | Итоговая сумма (в рублях) | float |
| `НДС` | Код НДС | int |

## Форматы вывода

**Detailed (по умолчанию)** - полный формат со всеми колонками:
- Дата и время
- Магазин
- Товар
- Цена
- Количество
- Итоговая сумма
- НДС

**Simple** - упрощенный формат для учета доходов/расходов:
- Дата и время
- Магазин
- Товар
- Доход (всегда 0 для чеков покупок)
- Расход (то же, что "Итоговая сумма")

```bash
# Пример использования simple формата
uv run main.py -f simple -p receipts.txt
```

## Структура проекта

```
AutoEco/
├── main.py              # CLI - обработка чеков из командной строки
├── telegram_bot.py      # Telegram бот для обработки чеков
├── parser.py            # Парсинг JSON в DataFrame
├── logger.py            # Настройка логирования
├── constants.py         # Константы (магазины, НДС)
├── pyproject.toml       # Конфигурация проекта
├── .env                 # Конфигурация (токены)
├── data/                # JSON файлы чеков (бэкап)
├── logs/                # Лог файлы
│   ├── autoeco.log      # Логи CLI
│   └── telegram_bot.log # Логи бота
└── output/              # Результаты
    ├── receipts.csv     # База данных CSV
    └── receipts.xlsx    # База данных Excel
```

## Зависимости

**Основные:**
- `requests` - для HTTP запросов к API
- `pandas` - для работы с данными
- `python-dotenv` - для переменных окружения
- `python-telegram-bot` - для Telegram бота (опционально)
- `openpyxl` - для работы с Excel файлами

## Логирование

Логи сохраняются в `logs/autoeco.log` и выводятся в консоль.
