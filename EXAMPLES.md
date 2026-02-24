# Примеры использования AutoEco

## CLI (Командная строка)

### Пример 1: Обработка одного чека

```bash
uv run main.py "t=20260224T1554&s=435.96&fn=7386440800034399&i=21016&fp=2305794663&n=1"
```

**Результат:**
- Скачан JSON чек в `data/response_YYYYMMDD_HHMMSS.json`
- Добавлены записи в `output/receipts.csv` и `output/receipts.xlsx`
- Логи в `logs/autoeco.log`

### Пример 2: Обработка нескольких чеков

```bash
uv run main.py \
  "t=20260224T1554&s=435.96&fn=7386440800034399&i=21016&fp=2305794663&n=1" \
  "t=20260225T1200&s=123.45&fn=7386440800034399&i=21017&fp=2305794664&n=1" \
  "t=20260226T1530&s=678.90&fn=7386440800034399&i=21018&fp=2305794665&n=1"
```

### Пример 3: Обработка из файла

**Создайте файл `my_receipts.txt`:**
```
t=20260224T1554&s=435.96&fn=7386440800034399&i=21016&fp=2305794663&n=1
t=20260225T1200&s=123.45&fn=7386440800034399&i=21017&fp=2305794664&n=1
t=20260226T1530&s=678.90&fn=7386440800034399&i=21018&fp=2305794665&n=1
```

**Обработайте:**
```bash
uv run main.py -p my_receipts.txt
```

### Пример 4: Использование упрощенного формата

```bash
# Один чек в simple формате
uv run main.py -f simple "t=20260224T1554&s=435.96&fn=7386440800034399&i=21016&fp=2305794663&n=1"

# Файл с чеками в simple формате
uv run main.py -f simple -p my_receipts.txt
```

**Результат (simple формат):**
| Дата и время | Магазин | Товар | Доход | Расход |
|--------------|---------|-------|-------|--------|
| 24.02.2026 15:54 | Пятерочка | Хлеб | 0.0 | 45.50 |
| 24.02.2026 15:54 | Пятерочка | Молоко | 0.0 | 89.90 |

**Результат (detailed формат):**
| Дата и время | Магазин | Товар | Цена | Количество | Итоговая сумма | НДС |
|--------------|---------|-------|------|------------|----------------|-----|
| 24.02.2026 15:54 | Пятерочка | Хлеб | 45.50 | 1.0 | 45.50 | 10% |
| 24.02.2026 15:54 | Пятерочка | Молоко | 89.90 | 1.0 | 89.90 | 10% |

---

## Telegram Bot

### Пример 1: Базовый сценарий

**1. Запустите бота:**
```bash
uv run telegram_bot.py
```

**2. В Telegram:**
```
Вы: /start
Бот: 🧾 AutoEco Receipt Bot
     Привет! Я помогу вам обработать чеки.
     
     📋 Как пользоваться:
     1. Отправьте мне QR-код чека (строку)
     2. Я обработаю чек и добавлю в базу данных
     ...

Вы: t=20260224T1554&s=435.96&fn=7386440800034399&i=21016&fp=2305794663&n=1

Бот: ⏳ Обрабатываю чек...
     ✅ Чек успешно обработан!
     📊 Добавлено записей: 15
     💾 Формат: detailed
     📁 Сохранено в: output/receipts.csv и output/receipts.xlsx
```

### Пример 2: Смена формата вывода

```
Вы: /format
Бот: Текущий формат: detailed
     
     Использование:
     /format detailed - Полный формат
     /format simple - Упрощенный формат

Вы: /format simple
Бот: ✅ Формат изменен на: simple

Вы: t=20260224T1554&s=435.96&fn=7386440800034399&i=21016&fp=2305794663&n=1
Бот: ✅ Чек успешно обработан!
     📊 Добавлено записей: 15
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

### Пример 4: Массовая обработка

Просто отправляйте чеки один за другим:

```
Вы: t=20260224T1554&s=435.96&fn=7386440800034399&i=21016&fp=2305794663&n=1
Бот: ✅ Чек успешно обработан!

Вы: t=20260225T1200&s=123.45&fn=7386440800034399&i=21017&fp=2305794664&n=1
Бот: ✅ Чек успешно обработан!

Вы: t=20260226T1530&s=678.90&fn=7386440800034399&i=21018&fp=2305794665&n=1
Бот: ✅ Чек успешно обработан!

Вы: /status
Бот: 📊 Статистика базы данных
     📦 Всего записей: 45
```

---

## Python API

### Пример 1: Прямое использование функций

```python
from pathlib import Path
from main import main

# Обработать один чек (detailed формат)
qraw = "t=20260224T1554&s=435.96&fn=7386440800034399&i=21016&fp=2305794663&n=1"
df = main(qraw, format_type="detailed")

print(f"Обработано {len(df)} записей")
print(df.head())
```

### Пример 2: Обработка нескольких чеков

```python
from main import main

qraw_list = [
    "t=20260224T1554&s=435.96&fn=7386440800034399&i=21016&fp=2305794663&n=1",
    "t=20260225T1200&s=123.45&fn=7386440800034399&i=21017&fp=2305794664&n=1",
    "t=20260226T1530&s=678.90&fn=7386440800034399&i=21018&fp=2305794665&n=1",
]

for idx, qraw in enumerate(qraw_list, 1):
    print(f"Обработка чека {idx}/{len(qraw_list)}")
    df = main(qraw, format_type="simple")
    print(f"✓ Добавлено {len(df)} записей")
```

### Пример 3: Работа с парсером напрямую

```python
from pathlib import Path
from parser import parse_receipts_to_dataframe, save_dataframe

# Парсить все JSON файлы из папки data/
df = parse_receipts_to_dataframe(Path("data"), format_type="detailed")

print(f"Всего записей: {len(df)}")
print(f"Уникальных магазинов: {df['Магазин'].nunique()}")
print(f"Общая сумма: {df['Итоговая сумма'].sum():.2f} руб.")

# Сохранить в другой файл
save_dataframe(df, Path("my_receipts.csv"), file_format="csv")
```

### Пример 4: Анализ данных

```python
import pandas as pd
from pathlib import Path

# Загрузить базу данных
df = pd.read_csv("output/receipts.csv", encoding="utf-8-sig")

# Статистика по магазинам
shops = df.groupby("Магазин")["Итоговая сумма"].agg(["sum", "count"])
print("\nСтатистика по магазинам:")
print(shops)

# Топ-10 самых дорогих товаров
top_items = df.nlargest(10, "Итоговая сумма")[["Товар", "Магазин", "Итоговая сумма"]]
print("\nТоп-10 самых дорогих товаров:")
print(top_items)

# Траты по датам
df["Дата"] = pd.to_datetime(df["Дата и время"], format="%d.%m.%Y %H:%M")
daily = df.groupby(df["Дата"].dt.date)["Итоговая сумма"].sum()
print("\nТраты по дням:")
print(daily)
```

---

## Комбинированное использование

### Сценарий: CLI + Telegram Bot одновременно

**Терминал 1 (Telegram Bot):**
```bash
uv run telegram_bot.py
```

**Терминал 2 (CLI обработка):**
```bash
uv run main.py -p batch_receipts.txt
```

**Telegram:**
```
Отправляете чеки боту в реальном времени
```

**Результат:**
- Все чеки (из CLI и Telegram) попадают в одну общую базу данных
- `output/receipts.csv` содержит данные из обоих источников
- Можно использовать `/status` в боте для просмотра общей статистики

---

## Автоматизация

### Cron задача для регулярной обработки

```bash
# Редактировать crontab
crontab -e

# Добавить строку (обработка каждый день в 23:00)
0 23 * * * cd /path/to/AutoEco && /usr/local/bin/uv run main.py -p /path/to/daily_receipts.txt >> /var/log/autoeco_cron.log 2>&1
```

### Systemd сервис для Telegram бота

Создайте `/etc/systemd/system/autoeco-bot.service`:

```ini
[Unit]
Description=AutoEco Telegram Bot
After=network.target

[Service]
Type=simple
User=your_user
WorkingDirectory=/path/to/AutoEco
Environment="PATH=/usr/local/bin:/usr/bin"
ExecStart=/usr/local/bin/uv run telegram_bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Запуск:
```bash
sudo systemctl daemon-reload
sudo systemctl enable autoeco-bot
sudo systemctl start autoeco-bot
sudo systemctl status autoeco-bot
```
