# finance-cli — трекер личных финансов

Итоговый проект по курсу «Программирование на Python». Консольная утилита для учёта доходов и расходов, фильтрации транзакций и расчёта финансовой статистики.

## 1. Возможности

- хранение доходов и расходов в JSON или CSV;
- фильтрация по категории, минимальной сумме, периоду и типу операции;
- расчёт общего дохода, общего расхода и баланса;
- группировка расходов по категориям и расчёт средней траты;
- три CLI-режима: `process`, `analyze`, `stats`;
- логирование в консоль и `data/app.log`;
- юнит-тестирование и измерение производительности.

## 2. Требования

- Python 3.10 или новее;
- Git;
- для тестирования: `pytest` и `coverage`.

В рабочем режиме используются только модули стандартной библиотеки Python.

## 3. Установка в Ubuntu

```bash
git clone https://github.com/closedseome/finance-cli.git
cd finance-cli
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

При работе в Windows `cmd` активация окружения выглядит так:

```bat
.venv\Scripts\activate.bat
```

## 4. Формат входных данных

Поддерживаются файлы `.json` и `.csv`. JSON должен содержать список объектов. Обязательные поля:

| Поле | Тип | Значения / назначение |
|---|---|---|
| `amount` | число | положительная сумма операции |
| `category` | строка | категория: продукты, аренда, зарплата и т. п. |
| `date` | строка | дата в формате `YYYY-MM-DD` |
| `type` | строка | `income` или `expense` |
| `description` | строка | необязательный комментарий |

Пример `data/transactions.json`:

```json
[
  {"amount": 50000.0, "category": "зарплата", "date": "2026-11-05", "type": "income", "description": "Зарплата за ноябрь"},
  {"amount": 3500.0, "category": "продукты", "date": "2026-11-10", "type": "expense", "description": "Покупка продуктов"}
]
```

## 5. Запуск программы

У `--input`, `--output` и `--mode` есть короткие варианты `-i`, `-o`, `-m`. Все три аргумента обязательны.

```bash
# 1. Оставить расходы по категории «продукты» и сохранить список операций
python main.py -i data/transactions.json -o data/output.json -m process --category продукты -v

# 2. Проанализировать операции от 2000 и больше
python main.py -i data/transactions.json -o data/analyze.json -m analyze --min-amount 2000

# 3. Посчитать статистику за ноябрь 2026 года
python main.py -i data/transactions.json -o data/stats.json -m stats --start 2026-11-01 --end 2026-11-30

# 4. Загрузить CSV и вывести статистику
python main.py -i data/transactions.csv -o data/csv-stats.json -m stats

# Справка и версия
python main.py --help
python main.py --version
```

### Аргументы CLI

| Аргумент | Короткий | Тип | Назначение |
|---|---|---|---|
| `--input` | `-i` | путь | обязательный входной JSON/CSV |
| `--output` | `-o` | путь | обязательный выходной JSON |
| `--mode` | `-m` | выбор | обязательный режим: `process`, `analyze`, `stats` |
| `--category` | — | строка | фильтр категории |
| `--min-amount` | — | float | минимальная сумма |
| `--start` | — | дата | начало периода; используется вместе с `--end` |
| `--end` | — | дата | конец периода; используется вместе с `--start` |
| `--type` | — | выбор | `income` или `expense` |
| `--verbose` | `-v` | флаг | подробные сообщения уровня DEBUG |
| `--help` | `-h` | флаг | показать справку |
| `--version` | — | флаг | показать версию |

### Режимы работы

- `process` — применяет фильтры и сохраняет отобранные операции списком.
- `analyze` — сохраняет сводку и список отобранных операций.
- `stats` — сохраняет финансовую сводку: доходы, расходы, баланс, расходы по категориям и среднюю трату.

Если фильтры не указаны, обрабатываются все операции.

### Коды выхода

| Код | Значение |
|---:|---|
| `0` | успешное выполнение |
| `1` | входной файл не найден |
| `2` | ошибка доступа или ввода-вывода |
| `3` | неверные данные или параметры предметной области |

## 6. Архитектура

```text
finance-cli/
├── README.md
├── REPORT.md
├── PRESENTATION.md
├── GIT_WORKFLOW.md
├── main.py
├── pyproject.toml
├── requirements.txt
├── data/
│   ├── transactions.json
│   └── transactions.csv
├── src/financecli/
│   ├── __init__.py
│   ├── logger.py
│   ├── factories/       # фабрики-замыкания фильтров
│   ├── decorators/      # log_calls, count_calls, measure_time
│   ├── analyzers/       # FinanceTracker и статистика
│   └── pipeline/        # последовательная обработка
├── tests/               # юнит-тесты
├── profiling/           # cProfile и timeit
├── presentation/        # PPTX, PDF и скрипт сборки слайдов
├── examples/
└── .github/workflows/   # автоматический запуск тестов
```

## 7. Запуск тестов и проверка покрытия

```bash
python -m pytest tests/ -v
coverage run -m pytest tests/ -v
coverage report
coverage report --fail-under=75
```

Цель проекта — не менее 15 тестов и покрытие кода не ниже 75%. Фактические значения следует брать из вывода команд на вашей машине и переносить в `REPORT.md`.

## 8. Профилирование

```bash
# Топ-5 функций приложения через cProfile
python profiling/profile_app.py

# Измерение двух функций и сравнение трёх режимов через timeit
python profiling/benchmark.py
```

`profile_app.py` показывает топ-5 функций по накопленному времени через cProfile. `benchmark.py` сравнивает операции, соответствующие режимам `process`, `analyze` и `stats`, а также измеряет фильтр категории и расчёт статистики через `timeit`. В отчёт нужно перенести результаты запуска на компьютере автора.

## 9. Логирование

Логи записываются одновременно в консоль и `data/app.log`. Используются уровни `DEBUG`, `INFO`, `WARNING` и `ERROR`. Флаг `--verbose` включает подробный вывод в консоль; файл продолжает пополняться в режиме append.

## 10. Установка пакета и CI

Для бонусного задания доступна установка в editable-режиме:

```bash
python -m pip install -e ".[dev]"
```

GitHub Actions автоматически запускает тесты и проверяет порог покрытия при `push` и `pull_request`.

## 11. Автор

- GitHub: `closedseome`
- Автор: `Широких В.Г.`
- Группа: `ИТ-5`
- Репозиторий: `https://github.com/closedseome/finance-cli`
