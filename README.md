# AutoEco

Приложение для работы с чеками: загрузка через API и анализ данных.

## Установка

```bash
# Клонировать репозиторий
git clone <repository-url>
cd AutoEco

# Установить зависимости через uv
uv sync
```

## Настройка

Создайте файл `.env` в корне проекта:

```env
PROVERKA_URL=https://proverkacheka.com/api/v1/check/get
API_TOKEN=your_api_token_here
```

## Использование

### 1. Загрузка чеков через API

```python
from pathlib import Path
from main import main

# Загрузить чек
qraw = "your_qr_code_data"
token = "your_api_token"
data_path = Path("data")

result = main(qraw, token, data_path)
```

### 2. Парсинг чеков в DataFrame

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

## Структура проекта

```
AutoEco/
├── main.py          # Загрузка чеков через API
├── parser.py        # Парсинг JSON в DataFrame
├── logger.py        # Настройка логирования
├── data/            # JSON файлы чеков
├── logs/            # Лог файлы
├── output/          # Результаты (CSV, Excel)
└── .env             # Конфигурация (не в git)
```

## Зависимости

- `requests` - для HTTP запросов
- `pandas` - для работы с данными
- `python-dotenv` - для переменных окружения

## Логирование

Логи сохраняются в `logs/autoeco.log` и выводятся в консоль.
