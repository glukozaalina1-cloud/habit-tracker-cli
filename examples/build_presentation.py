"""Regenerate the nine-slide project presentation PDF."""
from pathlib import Path
import platform
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "presentation.pdf"
WIDTH, HEIGHT = 960, 540
def find_font(candidates: list[Path]) -> Path:
    """Find a Unicode TrueType font available on the current OS."""
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    searched = ", ".join(str(path) for path in candidates)
    raise FileNotFoundError(
        "Не найден шрифт с поддержкой кириллицы. "
        f"Установите DejaVu Sans или Arial. Проверены: {searched}"
    )


if platform.system() == "Windows":
    font_candidates = [
        Path("C:/Windows/Fonts/arial.ttf"),
        Path("C:/Windows/Fonts/DejaVuSans.ttf"),
    ]
    bold_candidates = [
        Path("C:/Windows/Fonts/arialbd.ttf"),
        Path("C:/Windows/Fonts/DejaVuSans-Bold.ttf"),
    ]
elif platform.system() == "Darwin":
    font_candidates = [
        Path("/System/Library/Fonts/Supplemental/Arial.ttf"),
        Path("/Library/Fonts/Arial.ttf"),
        Path("/usr/local/share/fonts/DejaVuSans.ttf"),
    ]
    bold_candidates = [
        Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf"),
        Path("/Library/Fonts/Arial Bold.ttf"),
        Path("/usr/local/share/fonts/DejaVuSans-Bold.ttf"),
    ]
else:
    font_candidates = [
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
        Path("/usr/local/share/fonts/DejaVuSans.ttf"),
    ]
    bold_candidates = [
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
        Path("/usr/local/share/fonts/DejaVuSans-Bold.ttf"),
    ]

FONT = find_font(font_candidates)
BOLD = find_font(bold_candidates)
pdfmetrics.registerFont(TTFont("DejaVu", str(FONT)))
pdfmetrics.registerFont(TTFont("DejaVu-Bold", str(BOLD)))
BLUE = colors.HexColor("#2563EB")
NAVY = colors.HexColor("#172554")
PALE = colors.HexColor("#EFF6FF")
INK = colors.HexColor("#172033")
MUTED = colors.HexColor("#64748B")
WHITE = colors.white
pdf = canvas.Canvas(str(OUTPUT), pagesize=(WIDTH, HEIGHT))


def slide(section: str, heading: str, number: int) -> None:
    pdf.setFillColor(WHITE)
    pdf.rect(0, 0, WIDTH, HEIGHT, fill=1, stroke=0)
    pdf.setFillColor(NAVY)
    pdf.rect(0, HEIGHT - 12, WIDTH, 12, fill=1, stroke=0)
    pdf.setFillColor(BLUE)
    pdf.setFont("DejaVu-Bold", 11)
    pdf.drawString(54, HEIGHT - 54, section.upper())
    pdf.setFillColor(INK)
    pdf.setFont("DejaVu-Bold", 27)
    pdf.drawString(54, HEIGHT - 92, heading)
    pdf.setStrokeColor(colors.HexColor("#DCE5F2"))
    pdf.line(54, 42, WIDTH - 54, 42)
    pdf.setFillColor(MUTED)
    pdf.setFont("DejaVu", 9)
    pdf.drawString(54, 24, "HABIT TRACKER CLI · ИТОГОВЫЙ ПРОЕКТ · ВАРИАНТ 4")
    pdf.drawRightString(WIDTH - 54, 24, f"{number} / 9")


def panel(x: int, y: int, width: int, title: str, lines: list[str]) -> None:
    height = 50 + len(lines) * 25
    pdf.setFillColor(PALE)
    pdf.roundRect(x, y - height, width, height, 12, fill=1, stroke=0)
    pdf.setFillColor(NAVY)
    pdf.setFont("DejaVu-Bold", 15)
    pdf.drawString(x + 18, y - 28, title)
    pdf.setFillColor(INK)
    pdf.setFont("DejaVu", 11)
    for index, line in enumerate(lines):
        pdf.drawString(x + 18, y - 55 - index * 23, "• " + line)


# 1. Title
slide("Итоговый проект · Python", "Habit Tracker CLI", 1)
pdf.setFillColor(NAVY); pdf.setFont("DejaVu-Bold", 24)
pdf.drawString(66, 340, "Трекер привычек")
pdf.setFillColor(INK); pdf.setFont("DejaVu", 16)
pdf.drawString(66, 302, "Разработка профессиональной консольной утилиты")
pdf.drawString(66, 270, "Вариант 4 · Python · JSON")
pdf.setFillColor(PALE); pdf.roundRect(650, 205, 230, 160, 18, fill=1, stroke=0)
pdf.setFillColor(BLUE); pdf.setFont("DejaVu-Bold", 52)
pdf.drawCentredString(765, 292, "✓")
pdf.setFillColor(NAVY); pdf.setFont("DejaVu-Bold", 17)
pdf.drawCentredString(765, 250, "habits / streaks")
pdf.setFillColor(MUTED); pdf.setFont("DejaVu", 12)
pdf.drawString(66, 170, "Автор: Зиганшина Алина Руслановна")
pdf.drawString(66, 145, "Группа: ИТ-3")
pdf.drawString(66, 120, "Репозиторий: github.com/glukozaalina1-cloud/habit-tracker-cli")
pdf.showPage()

# 2. Domain
slide("Предметная область", "Зачем нужен трекер привычек", 2)
panel(60, 390, 390, "Цель проекта", [
    "Хранить ежедневные отметки", "Следить за регулярностью",
    "Оценивать выполнение недельной цели",
])
panel(510, 390, 390, "Формат данных", [
    "JSON-массив привычек", "name и category",
    "goal_per_week и dates",
])
pdf.setFillColor(NAVY); pdf.setFont("DejaVu-Bold", 14)
pdf.drawString(80, 145, "Пример записи")
pdf.setFillColor(PALE); pdf.roundRect(60, 65, 840, 65, 9, fill=1, stroke=0)
pdf.setFillColor(INK); pdf.setFont("DejaVu", 11)
pdf.drawString(80, 105, '{ "name": "Зарядка", "category": "здоровье", "goal_per_week": 5,')
pdf.drawString(80, 82, '  "dates": ["2026-12-17", "2026-12-18", "2026-12-19"] }')
pdf.showPage()

# 3. Architecture
slide("Архитектура", "Как устроен проект", 3)
items = [
    (60, 300, 180, "main.py", "argparse / CLI"),
    (285, 300, 180, "HabitTracker", "модель / статистика"),
    (510, 300, 180, "Factories", "фильтры-замыкания"),
    (735, 300, 165, "Pipeline", "process()"),
]
for x, y, width, title, detail in items:
    pdf.setFillColor(PALE); pdf.roundRect(x, y, width, 74, 10, fill=1, stroke=0)
    pdf.setFillColor(NAVY); pdf.setFont("DejaVu-Bold", 14)
    pdf.drawCentredString(x + width / 2, y + 44, title)
    pdf.setFillColor(MUTED); pdf.setFont("DejaVu", 10)
    pdf.drawCentredString(x + width / 2, y + 22, detail)
for left, right in [(240, 285), (465, 510), (690, 735)]:
    pdf.setStrokeColor(BLUE); pdf.setLineWidth(2)
    pdf.line(left, 337, right, 337)
    pdf.line(right - 7, 342, right, 337)
    pdf.line(right - 7, 332, right, 337)
panel(80, 230, 800, "Служебные компоненты", [
    "decorators/ — log_calls, count_calls, retry, measure_time",
    "logger.py — консоль и файл", "tests/ — автоматическая проверка",
])
pdf.showPage()

# 4. CLI
slide("Интерфейс", "Три режима работы CLI", 4)
panel(60, 390, 255, "process", [
    "Фильтрация привычек", "Расчёт серий и процентов", "Сохранение списка в JSON",
])
panel(350, 390, 255, "analyze", [
    "Записи и статистика", "Полный обзор привычек", "Результат в JSON",
])
panel(640, 390, 255, "stats", [
    "Общая статистика", "Категории и серии", "Проценты выполнения",
])
pdf.setFillColor(PALE); pdf.roundRect(60, 80, 840, 90, 10, fill=1, stroke=0)
pdf.setFillColor(NAVY); pdf.setFont("DejaVu-Bold", 13)
pdf.drawString(80, 145, "Пример запуска")
pdf.setFillColor(INK); pdf.setFont("DejaVu", 10)
pdf.drawString(80, 120, "python main.py -i data/habits.json -o data/result.json --mode process --category здоровье")
pdf.drawString(80, 98, "Дополнительные аргументы: --min-streak, --min-per-week, --as-of, --verbose")
pdf.showPage()

# 5. Logic
slide("Логика", "Фильтры и анализ привычек", 5)
panel(60, 390, 410, "Фабрики-замыкания", [
    "create_streak_filter(min_streak)",
    "create_frequency_filter(min_per_week)",
    "create_category_filter(category)", "create_pipeline(filters)",
])
panel(500, 390, 400, "Метрики", [
    "Текущая серия — дни подряд", "Самая длинная серия за историю",
    "Процент недельной цели", "Группировка по категориям",
])
pdf.setFillColor(PALE); pdf.roundRect(60, 80, 840, 75, 10, fill=1, stroke=0)
pdf.setFillColor(INK); pdf.setFont("DejaVu", 11)
pdf.drawString(80, 125, "Два конструктора: HabitTracker.from_json(path)")
pdf.drawString(80, 102, "и HabitTracker.from_habits_list(habits).")
pdf.showPage()

# 6. Logging
slide("Надёжность", "Логирование и обработка ошибок", 6)
panel(60, 390, 390, "Логирование", [
    "DEBUG / INFO / WARNING / ERROR", "Консоль и data/app.log",
    "--verbose включает DEBUG", "Файл открыт в режиме добавления",
])
panel(510, 390, 390, "Коды завершения", [
    "0 — успех", "1 — файл не найден", "2 — ошибка записи",
    "3 — некорректные данные",
])
pdf.setFillColor(PALE); pdf.roundRect(60, 80, 840, 75, 10, fill=1, stroke=0)
pdf.setFillColor(INK); pdf.setFont("DejaVu", 11)
pdf.drawString(80, 125, "Ошибки обрабатываются логгером без traceback.")
pdf.drawString(80, 102, "В src/ нет print(): вывод выполняется через logging.")
pdf.showPage()

# 7. Tests
slide("Тестирование", "Автоматические проверки", 7)
for x, value, caption in [(100, "49", "тестов пройдено"),
                          (390, "0", "ошибок"), (680, "92%", "покрытие кода")]:
    pdf.setFillColor(PALE); pdf.roundRect(x, 205, 180, 145, 16, fill=1, stroke=0)
    pdf.setFillColor(BLUE); pdf.setFont("DejaVu-Bold", 38)
    pdf.drawCentredString(x + 90, 275, value)
    pdf.setFillColor(INK); pdf.setFont("DejaVu", 12)
    pdf.drawCentredString(x + 90, 242, caption)
pdf.setFillColor(NAVY); pdf.setFont("DejaVu-Bold", 14)
pdf.drawString(80, 150, "Проверяются")
pdf.setFillColor(INK); pdf.setFont("DejaVu", 10)
pdf.drawString(80, 122, "Фабрики · конструкторы · магические методы · декораторы · конвейер · CLI · ошибки · логирование")
pdf.drawString(80, 94, "coverage run --branch --source=habit_tracker -m unittest discover -s tests")
pdf.showPage()

# 8. Profiling
slide("Профилирование", "Измерения и оптимизация", 8)
panel(60, 390, 410, "timeit · 1000 вызовов", [
    "Фильтр категории: 0.000493 сек", "Фильтр частоты: 0.009951 сек",
    "Статистика: 0.039246 сек", "Самая длинная серия: 0.002089 сек",
])
panel(500, 390, 400, "CLI · среднее за запуск", [
    "process: 0.786474 сек", "analyze: 0.717470 сек",
    "stats: 0.726748 сек", "5 полных запусков каждого режима",
])
pdf.setFillColor(PALE); pdf.roundRect(60, 80, 840, 75, 10, fill=1, stroke=0)
pdf.setFillColor(INK); pdf.setFont("DejaVu", 11)
pdf.drawString(80, 125, "Оптимизация: кэширование преобразованных дат через functools.lru_cache.")
pdf.drawString(80, 102, "Топ-5 функций cProfile сохранён в папке profiling/.")
pdf.showPage()

# 9. Summary
slide("Итоги", "Результат проекта", 9)
panel(60, 390, 400, "Готово", [
    "Модульная архитектура src/", "Три режима CLI и JSON",
    "Фабрики, декораторы, classmethod", "Логирование, 49 тестов, профилирование",
])
panel(500, 390, 400, "Результат", [
    "Проект опубликован на GitHub",
    "Две feature-ветки объединены с main",
    "GitHub Actions: Python 3.10–3.13",
    "Покрытие тестами — 92%",
])
pdf.setFillColor(NAVY); pdf.setFont("DejaVu-Bold", 20)
pdf.drawCentredString(WIDTH / 2, 95, "Спасибо за внимание!")
pdf.save()
print(OUTPUT)
