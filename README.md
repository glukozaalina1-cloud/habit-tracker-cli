# Habit Tracker CLI

Консольная утилита для ведения списка привычек, фильтрации записей и анализа регулярности выполнения. Проект выполнен для итоговой работы по курсу «Программирование на Python», вариант 4 — **трекер привычек**.

## Возможности

- загрузка привычек из JSON и сохранение результата в JSON;
- фильтрация по текущей серии, частоте за последние семь дней и категории;
- расчёт текущей и самой длинной серии выполнения;
- расчёт процента выполнения недельной цели;
- статистика по категориям и отдельным привычкам;
- логирование в консоль и `data/app.log`;
- три режима CLI: `process`, `analyze`, `stats`;
- автоматический запуск тестов через GitHub Actions при push и pull request.

## Требования

- Python 3.10 или новее;
- для тестирования и измерения покрытия — пакет `coverage`.

## Установка

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Linux/macOS:
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install -e .
```

Запуск без установки пакета также поддерживается: `python main.py ...`.

## Структура каталогов

```text
habit-tracker-cli/
├── README.md
├── REPORT.md
├── presentation.pdf
├── LICENSE
├── pyproject.toml
├── requirements.txt
├── .gitignore
├── .github/workflows/tests.yml
├── main.py
├── data/
│   └── habits.json
├── src/habit_tracker/
│   ├── __init__.py
│   ├── logger.py
│   ├── factories/filters.py
│   ├── decorators/tools.py
│   ├── analyzers/habit_tracker.py
│   └── pipeline/processor.py
├── tests/
└── examples/
```

## Формат входного файла

Входной файл — JSON-массив объектов. Каждый объект содержит четыре поля:

| Поле | Тип | Назначение |
|---|---|---|
| `name` | `str` | название привычки |
| `category` | `str` | категория привычки |
| `goal_per_week` | `int` от 0 до 7 | плановое количество выполнений за неделю |
| `dates` | `list[str]` | даты выполнения в формате `YYYY-MM-DD` |

Пример:

```json
[
  {
    "name": "Зарядка",
    "category": "здоровье",
    "goal_per_week": 5,
    "dates": ["2026-12-17", "2026-12-18", "2026-12-19"]
  }
]
```

Даты учитываются как календарные дни. Текущая серия считается до указанной даты `--as-of` (или до сегодняшнего дня); если в текущий день отметки нет, допускается продолжение серии со вчерашнего дня.

## Аргументы командной строки

| Аргумент | Короткая форма | Обязательный | Назначение |
|---|---|---:|---|
| `--input` | `-i` | да | входной JSON-файл |
| `--output` | `-o` | да | файл результата |
| `--mode` | `-m` | да | режим `process`, `analyze` или `stats` |
| `--verbose` | `-v` | нет | подробный уровень логирования DEBUG |
| `--min-streak` | — | нет | минимальная текущая серия в днях |
| `--min-per-week` | — | нет | минимальное число отметок за последние 7 дней |
| `--category` | — | нет | фильтр по категории |
| `--as-of` | — | нет | дата расчёта `YYYY-MM-DD` для воспроизводимых результатов |
| `--help` | `-h` | нет | справка |

## Примеры запуска

Из корня проекта:

```bash
python main.py --input data/habits.json --output data/output_process.json --mode process --category здоровье
python main.py -i data/habits.json -o data/output_streak.json -m process --min-streak 2 --as-of 2026-12-19
python main.py -i data/habits.json -o data/output_analyze.json -m analyze --as-of 2026-12-19
python main.py -i data/habits.json -o data/output_stats.json -m stats --verbose --as-of 2026-12-19
python main.py --help
```

Коды завершения: `0` — успех; `1` — входной файл не найден; `2` — ошибка записи результата; `3` — некорректные входные данные.

## Архитектура и навыки курса

- `HabitTracker`: инкапсуляция, `__len__`, `__str__`, `__call__`, `__iter__`, два альтернативных конструктора `from_json` и `from_habits_list`.
- `factories/filters.py`: независимые фабрики-замыкания `create_streak_filter`, `create_frequency_filter`, `create_category_filter`, `create_pipeline`.
- `decorators/tools.py`: `@log_calls`, `@count_calls`, `@retry` и дополнительный `@measure_time`; декораторы используют `functools.wraps`.
- `HabitPipeline`: последовательное применение фильтров и сортировка по имени.
- `logger.py`: DEBUG/INFO/WARNING/ERROR, консоль и файл в режиме добавления.
- `main.py`: CLI на `argparse`; логика предметной области вынесена в пакет `src/`.

## Тестирование и покрытие

В проекте **54 автоматических теста** в трёх наборах:

| Файл | Количество тестов | Что проверяется |
|---|---:|---|
| `tests/test_analyzers.py` | 24 | модель привычек, валидация, серии, статистика, JSON |
| `tests/test_factories.py` | 14 | фабрики фильтров и замыкания |
| `tests/test_pipeline.py` | 16 | конвейер, декораторы, логирование и CLI |
| **Всего** | **54** | |

Зафиксированные результаты последней проверки в отчёте проекта: **54 теста пройдены, ошибок и провалов нет; покрытие строк — 94%, покрытие ветвей — 85,2% (46 из 54)**. Это разные показатели: процент ветвей не следует смешивать с покрытием строк.

Запуск тестов:

```bash
python -m unittest discover -s tests -v
```

Проверка покрытия:

```bash
python -m coverage run --branch --source=habit_tracker -m unittest discover -s tests
python -m coverage report
```

Порог покрытия строк, установленный в `pyproject.toml`, — 70%. В CI дополнительно запускается отчёт coverage.py с проверкой этого порога.

## Автоматическая проверка GitHub Actions

Workflow `.github/workflows/tests.yml` запускает unit-тесты на Python 3.10, 3.11, 3.12 и 3.13 при push в `main` и `feature/**`, а также при pull request в `main`. Проверка покрытия выполняется в job для Python 3.11; команда завершается ошибкой, если покрытие строк ниже 70%.

## Профилирование

```bash
python -m cProfile -o profiling/stats.prof main.py -i data/habits.json -o data/profile_output.json -m stats --as-of 2026-12-19
python -c "import pstats; pstats.Stats('profiling/stats.prof').sort_stats('cumulative').print_stats(5)"
python examples/profile_project.py
```

Скрипт `examples/profile_project.py` измеряет несколько операций через `timeit` и сохраняет результаты в `profiling/`. Результаты профилирования следует обновлять после изменения кода и переносить фактические цифры в `REPORT.md`.

## Автор и репозиторий

- Автор: **Зиганшина Алина Руслановна**
- Группа: **ИТ-3**
- GitHub: https://github.com/glukozaalina1-cloud/habit-tracker-cli
