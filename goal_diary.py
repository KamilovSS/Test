"""
Генератор PDF-дневника достижения целей.

Три сферы: Здоровье, Работа, Религия (Ислам).
Структура: 3 цели на месяц -> 3 цели на неделю -> 3 цели на день,
все связаны с целями месяца.

Использование:
    python goal_diary.py --year 2026 --month 5 --output diary_may_2026.pdf
"""

from __future__ import annotations

import argparse
import calendar
import datetime as dt
from dataclasses import dataclass
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


FONT_REG = "DejaVuSans"
FONT_BOLD = "DejaVuSans-Bold"

MONTH_NAMES_RU = [
    "", "Январь", "Февраль", "Март", "Апрель", "Май", "Июнь",
    "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь",
]

WEEKDAYS_RU = [
    "Понедельник", "Вторник", "Среда", "Четверг",
    "Пятница", "Суббота", "Воскресенье",
]

PRAYERS = ["Фаджр", "Зухр", "Аср", "Магриб", "Иша"]


@dataclass(frozen=True)
class Sphere:
    name: str
    subtitle: str
    color: colors.Color


SPHERES = [
    Sphere(
        "Здоровье",
        "спорт • питание • сон • восстановление",
        colors.HexColor("#2e7d32"),
    ),
    Sphere(
        "Работа",
        "задачи • блог • развитие навыков",
        colors.HexColor("#1565c0"),
    ),
    Sphere(
        "Религия (Ислам)",
        "намаз • Коран • зикр • знание",
        colors.HexColor("#6a1b9a"),
    ),
]


def register_fonts() -> None:
    base = Path("/usr/share/fonts/truetype/dejavu")
    pdfmetrics.registerFont(TTFont(FONT_REG, str(base / "DejaVuSans.ttf")))
    pdfmetrics.registerFont(TTFont(FONT_BOLD, str(base / "DejaVuSans-Bold.ttf")))


def draw_page_frame(c: canvas.Canvas, title: str, subtitle: str | None = None) -> None:
    width, height = A4
    c.setFillColor(colors.HexColor("#1a1a1a"))
    c.setFont(FONT_BOLD, 20)
    c.drawString(20 * mm, height - 22 * mm, title)
    if subtitle:
        c.setFont(FONT_REG, 11)
        c.setFillColor(colors.HexColor("#555555"))
        c.drawString(20 * mm, height - 30 * mm, subtitle)
    c.setStrokeColor(colors.HexColor("#cccccc"))
    c.setLineWidth(0.5)
    c.line(20 * mm, height - 33 * mm, width - 20 * mm, height - 33 * mm)


def draw_checkbox(c: canvas.Canvas, x: float, y: float, size: float = 4 * mm) -> None:
    c.setStrokeColor(colors.HexColor("#777777"))
    c.setLineWidth(0.7)
    c.rect(x, y, size, size, stroke=1, fill=0)


def draw_write_lines(
    c: canvas.Canvas,
    x: float,
    y: float,
    width: float,
    count: int,
    gap: float = 7 * mm,
) -> float:
    c.setStrokeColor(colors.HexColor("#dddddd"))
    c.setLineWidth(0.4)
    for i in range(count):
        line_y = y - i * gap
        c.line(x, line_y, x + width, line_y)
    return y - count * gap


def draw_sphere_header(
    c: canvas.Canvas, sphere: Sphere, x: float, y: float, width: float
) -> float:
    c.setFillColor(sphere.color)
    c.rect(x, y - 9 * mm, width, 9 * mm, stroke=0, fill=1)
    c.setFillColor(colors.white)
    c.setFont(FONT_BOLD, 12)
    c.drawString(x + 3 * mm, y - 6 * mm, sphere.name)
    c.setFont(FONT_REG, 8)
    c.drawRightString(x + width - 3 * mm, y - 6 * mm, sphere.subtitle)
    c.setFillColor(colors.black)
    return y - 9 * mm


def draw_goals_block(
    c: canvas.Canvas,
    sphere: Sphere,
    x: float,
    y: float,
    width: float,
    goal_count: int = 3,
    with_checkbox: bool = False,
    line_gap: float = 7 * mm,
) -> float:
    y = draw_sphere_header(c, sphere, x, y, width)
    y -= 4 * mm
    c.setFont(FONT_REG, 10)
    c.setFillColor(colors.HexColor("#444444"))
    for i in range(1, goal_count + 1):
        c.drawString(x + 2 * mm, y, f"{i}.")
        line_x = x + 8 * mm
        if with_checkbox:
            draw_checkbox(c, x + width - 7 * mm, y - 1 * mm, 4 * mm)
            line_end = x + width - 10 * mm
        else:
            line_end = x + width - 2 * mm
        c.setStrokeColor(colors.HexColor("#cccccc"))
        c.line(line_x, y - 1.5 * mm, line_end, y - 1.5 * mm)
        y -= line_gap
    return y


def month_cover_page(c: canvas.Canvas, year: int, month: int) -> None:
    width, height = A4
    draw_page_frame(
        c,
        f"{MONTH_NAMES_RU[month].upper()} {year}",
        "Цели месяца — фундамент для недель и дней",
    )

    c.setFont(FONT_REG, 10)
    c.setFillColor(colors.HexColor("#333333"))
    intro = (
        "Запиши по 3 ключевых цели в каждой сфере. Все цели недели и дня "
        "должны вести к этим целям. Формулируй конкретно и измеримо."
    )
    c.drawString(20 * mm, height - 42 * mm, intro)

    y = height - 55 * mm
    block_w = width - 40 * mm
    for sphere in SPHERES:
        y = draw_goals_block(
            c, sphere, 20 * mm, y, block_w,
            goal_count=3, with_checkbox=True, line_gap=10 * mm,
        )
        y -= 8 * mm

    y -= 5 * mm
    c.setFont(FONT_BOLD, 12)
    c.setFillColor(colors.HexColor("#1a1a1a"))
    c.drawString(20 * mm, y, "Почему эти цели важны для меня:")
    y -= 5 * mm
    draw_write_lines(c, 20 * mm, y, block_w, 4, gap=7 * mm)

    c.setFont(FONT_REG, 8)
    c.setFillColor(colors.HexColor("#888888"))
    c.drawCentredString(width / 2, 15 * mm, "Обзор месяца")
    c.showPage()


def iso_weeks_in_month(year: int, month: int) -> list[tuple[dt.date, dt.date, int]]:
    first = dt.date(year, month, 1)
    last = dt.date(year, month, calendar.monthrange(year, month)[1])

    weeks: list[tuple[dt.date, dt.date, int]] = []
    cursor = first - dt.timedelta(days=first.weekday())
    while cursor <= last:
        start = cursor
        end = cursor + dt.timedelta(days=6)
        if end >= first and start <= last:
            weeks.append((start, end, start.isocalendar().week))
        cursor = end + dt.timedelta(days=1)
    return weeks


def week_page(
    c: canvas.Canvas,
    week_start: dt.date,
    week_end: dt.date,
    week_number: int,
    month_label: str,
) -> None:
    width, height = A4
    title = f"Неделя {week_number}"
    subtitle = (
        f"{week_start.strftime('%d.%m')} – {week_end.strftime('%d.%m.%Y')}"
        f"  •  связана с целями: {month_label}"
    )
    draw_page_frame(c, title, subtitle)

    y = height - 42 * mm
    block_w = width - 40 * mm

    c.setFont(FONT_BOLD, 11)
    c.setFillColor(colors.HexColor("#1a1a1a"))
    c.drawString(20 * mm, y, "Цели месяца (кратко перепиши для фокуса):")
    y -= 4 * mm
    y = draw_write_lines(c, 20 * mm, y - 2 * mm, block_w, 3, gap=6 * mm)

    y -= 4 * mm
    c.setFont(FONT_BOLD, 11)
    c.drawString(20 * mm, y, "Цели недели — по 3 в каждой сфере (из целей месяца):")
    y -= 4 * mm

    for sphere in SPHERES:
        y = draw_goals_block(
            c, sphere, 20 * mm, y, block_w,
            goal_count=3, with_checkbox=True, line_gap=8 * mm,
        )
        y -= 5 * mm

    y -= 2 * mm
    c.setFont(FONT_BOLD, 11)
    c.drawString(20 * mm, y, "Ретроспектива в конце недели:")
    y -= 5 * mm
    c.setFont(FONT_REG, 9)
    c.setFillColor(colors.HexColor("#555555"))
    c.drawString(20 * mm, y, "Что удалось? Что помешало? Что изменю на следующей неделе?")
    y -= 3 * mm
    draw_write_lines(c, 20 * mm, y, block_w, 4, gap=6 * mm)

    c.setFont(FONT_REG, 8)
    c.setFillColor(colors.HexColor("#888888"))
    c.drawCentredString(width / 2, 15 * mm, f"Неделя {week_number}")
    c.showPage()


def day_page(c: canvas.Canvas, day: dt.date) -> None:
    width, height = A4
    weekday = WEEKDAYS_RU[day.weekday()]
    title = f"{day.day} {MONTH_NAMES_RU[day.month].lower()} {day.year}"
    subtitle = f"{weekday}  •  неделя {day.isocalendar().week}"
    draw_page_frame(c, title, subtitle)

    block_w = width - 40 * mm
    y = height - 42 * mm

    c.setFont(FONT_BOLD, 10)
    c.setFillColor(colors.HexColor("#1a1a1a"))
    c.drawString(20 * mm, y, "Фокус недели (кратко):")
    y -= 4 * mm
    y = draw_write_lines(c, 20 * mm, y - 1 * mm, block_w, 2, gap=5.5 * mm)

    y -= 3 * mm
    c.setFont(FONT_BOLD, 11)
    c.drawString(20 * mm, y, "Три цели на сегодня в каждой сфере:")
    y -= 3 * mm

    for sphere in SPHERES:
        y = draw_goals_block(
            c, sphere, 20 * mm, y, block_w,
            goal_count=3, with_checkbox=True, line_gap=7 * mm,
        )
        y -= 3 * mm

    y -= 1 * mm
    draw_day_trackers(c, 20 * mm, y, block_w)

    c.setFont(FONT_REG, 8)
    c.setFillColor(colors.HexColor("#888888"))
    c.drawCentredString(width / 2, 15 * mm, day.strftime("%d.%m.%Y"))
    c.showPage()


def draw_day_trackers(c: canvas.Canvas, x: float, y: float, width: float) -> None:
    col_w = width / 3 - 3 * mm

    c.setFont(FONT_BOLD, 10)
    c.setFillColor(colors.HexColor("#6a1b9a"))
    c.drawString(x, y, "Намаз")
    c.setFillColor(colors.black)
    c.setFont(FONT_REG, 9)
    ty = y - 5 * mm
    for prayer in PRAYERS:
        draw_checkbox(c, x, ty - 1 * mm, 3.5 * mm)
        c.drawString(x + 6 * mm, ty, prayer)
        ty -= 5.5 * mm

    x2 = x + col_w + 5 * mm
    c.setFont(FONT_BOLD, 10)
    c.setFillColor(colors.HexColor("#2e7d32"))
    c.drawString(x2, y, "Здоровье")
    c.setFillColor(colors.black)
    c.setFont(FONT_REG, 9)
    ty = y - 5 * mm
    health_items = [
        "Вода 2 л", "Тренировка", "Шаги 8000+",
        "Сон 7–8 ч", "Питание по плану",
    ]
    for item in health_items:
        draw_checkbox(c, x2, ty - 1 * mm, 3.5 * mm)
        c.drawString(x2 + 6 * mm, ty, item)
        ty -= 5.5 * mm

    x3 = x2 + col_w + 5 * mm
    c.setFont(FONT_BOLD, 10)
    c.setFillColor(colors.HexColor("#1565c0"))
    c.drawString(x3, y, "Вечер")
    c.setFillColor(colors.black)
    c.setFont(FONT_REG, 8)
    c.drawString(x3, y - 5 * mm, "3 благодарности / итог дня:")
    draw_write_lines(c, x3, y - 8 * mm, col_w, 4, gap=5.5 * mm)


def build_diary(year: int, month: int, output: Path) -> None:
    register_fonts()
    c = canvas.Canvas(str(output), pagesize=A4)
    c.setTitle(f"Дневник целей — {MONTH_NAMES_RU[month]} {year}")
    c.setAuthor("Goal Diary Generator")

    month_cover_page(c, year, month)

    month_label = f"{MONTH_NAMES_RU[month]} {year}"
    for start, end, num in iso_weeks_in_month(year, month):
        week_page(c, start, end, num, month_label)

    days_in_month = calendar.monthrange(year, month)[1]
    for day_num in range(1, days_in_month + 1):
        day_page(c, dt.date(year, month, day_num))

    c.save()


def parse_args() -> argparse.Namespace:
    today = dt.date.today()
    p = argparse.ArgumentParser(description="Генератор PDF-дневника целей")
    p.add_argument("--year", type=int, default=today.year)
    p.add_argument("--month", type=int, default=today.month, choices=range(1, 13))
    p.add_argument("--output", type=Path, default=None)
    return p.parse_args()


def main() -> None:
    args = parse_args()
    output = args.output or Path(
        f"diary_{args.year}_{args.month:02d}.pdf"
    )
    build_diary(args.year, args.month, output)
    print(f"PDF создан: {output.resolve()}")


if __name__ == "__main__":
    main()
