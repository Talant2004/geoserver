#!/usr/bin/env python3
"""Сборка Word: техническая документация и руководство пользователя «Повилика».

Научное оформление: титул, колонтитулы, нумерация рисунков/таблиц,
акцентная палитра (тёмно-зелёный / уголь), таблицы с шапкой.
"""
from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent
REAL = ROOT / "screens" / "real"
SCH = ROOT / "screens"
LEGACY = ROOT  # 01-web-karta.png и др.
OUT = ROOT / "Техническая_документация_и_руководство_Повилика.docx"
DESKTOP = Path.home() / "Desktop" / "Техническая_документация_и_руководство_Повилика.docx"

# Палитра: фитосанитарная / академическая
INK = RGBColor(0x1A, 0x1A, 0x1A)
MUTED = RGBColor(0x4A, 0x55, 0x4A)
ACCENT = RGBColor(0x1B, 0x4D, 0x3E)  # тёмно-зелёный
ACCENT_SOFT = RGBColor(0x2E, 0x6B, 0x55)
RULE = RGBColor(0xC5, 0xD0, 0xC8)
TABLE_HDR_BG = "1B4D3E"
TABLE_ALT_BG = "F3F6F4"
CALLOUT_BG = "E8F0EC"
WARN_BG = "F5F0E6"

FIG = 0
TBL = 0


# ─── low-level helpers ───────────────────────────────────────────────


def set_run_font(run, size=11, bold=False, italic=False, color=None, name="Times New Roman"):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run._element.rPr.rFonts.set(qn("w:cs"), name)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = color or INK


def set_paragraph_spacing(p, *, before=0, after=6, line=1.15):
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line


def shade_cell(cell, hex_color: str):
    tc = cell._tePr if hasattr(cell, "_tePr") else cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), hex_color)
    shd.set(qn("w:val"), "clear")
    tcPr.append(shd)


def set_cell_borders(cell, color="C5D0C8", sz="4"):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), sz)
        el.set(qn("w:color"), color)
        tcBorders.append(el)
    tcPr.append(tcBorders)


def add_bottom_border(paragraph, color="1B4D3E", sz="18"):
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), sz)
    bottom.set(qn("w:space"), "8")
    bottom.set(qn("w:color"), color)
    pBdr.append(bottom)
    pPr.append(pBdr)


def add_page_number(paragraph):
    """Insert PAGE field into paragraph."""
    run = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_sep)
    run._r.append(fld_end)
    set_run_font(run, size=9, color=MUTED)


def configure_styles(doc: Document):
    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(11)
    normal.font.color.rgb = INK
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    pf = normal.paragraph_format
    pf.line_spacing = 1.15
    pf.space_after = Pt(6)

    for level, size in ((1, 16), (2, 13), (3, 12)):
        try:
            h = styles[f"Heading {level}"]
        except KeyError:
            continue
        h.font.name = "Times New Roman"
        h.font.size = Pt(size)
        h.font.bold = True
        h.font.color.rgb = ACCENT
        h._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        h.paragraph_format.space_before = Pt(14 if level == 1 else 10)
        h.paragraph_format.space_after = Pt(6)


def setup_header_footer(doc: Document):
    for i, section in enumerate(doc.sections):
        section.top_margin = Cm(2.0)
        section.bottom_margin = Cm(2.0)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(2.0)
        section.different_first_page_header_footer = True if i == 0 else False

        # First page: empty header/footer (title)
        fh = section.first_page_header
        fh.is_linked_to_previous = False
        for p in fh.paragraphs:
            p.clear()

        ff = section.first_page_footer
        ff.is_linked_to_previous = False
        for p in ff.paragraphs:
            p.clear()

        header = section.header
        header.is_linked_to_previous = False
        hp = header.paragraphs[0] if header.paragraphs else header.add_paragraph()
        hp.clear()
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        run = hp.add_run("ПО «Повилика»  ·  техническая документация и руководство")
        set_run_font(run, size=8, italic=True, color=MUTED)
        add_bottom_border(hp, color="C5D0C8", sz="6")

        footer = section.footer
        footer.is_linked_to_previous = False
        fp = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
        fp.clear()
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r1 = fp.add_run("—  ")
        set_run_font(r1, size=9, color=MUTED)
        add_page_number(fp)
        r2 = fp.add_run("  —")
        set_run_font(r2, size=9, color=MUTED)


# ─── content builders ────────────────────────────────────────────────


def add_heading(doc, text, level=1):
    p = doc.add_heading(text, level=level)
    for run in p.runs:
        set_run_font(run, size={1: 16, 2: 13, 3: 12}.get(level, 11), bold=True, color=ACCENT)
    if level == 1:
        add_bottom_border(p, color="1B4D3E", sz="12")
    return p


def add_p(
    doc,
    text,
    *,
    bold=False,
    italic=False,
    size=11,
    center=False,
    space_after=6,
    space_before=0,
    color=None,
    align=None,
):
    p = doc.add_paragraph()
    if center:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif align is not None:
        p.alignment = align
    set_paragraph_spacing(p, before=space_before, after=space_after)
    run = p.add_run(text)
    set_run_font(run, size=size, bold=bold, italic=italic, color=color)
    return p


def add_lead(doc, text):
    """Краткий вводный абзац под заголовком раздела."""
    return add_p(doc, text, italic=True, size=10, color=MUTED, space_after=10)


def add_bullet(doc, text, *, bold_prefix: str | None = None):
    p = doc.add_paragraph(style="List Bullet")
    set_paragraph_spacing(p, after=3)
    if bold_prefix:
        r0 = p.add_run(bold_prefix)
        set_run_font(r0, size=11, bold=True, color=ACCENT)
        r1 = p.add_run(text)
        set_run_font(r1, size=11)
    else:
        r = p.add_run(text)
        set_run_font(r, size=11)
    return p


def add_btn(doc, *names):
    p = doc.add_paragraph()
    set_paragraph_spacing(p, after=4)
    run = p.add_run("Элементы интерфейса: ")
    set_run_font(run, size=10, italic=True, color=MUTED)
    for i, n in enumerate(names):
        if i:
            r = p.add_run("  ·  ")
            set_run_font(r, size=10, color=MUTED)
        r = p.add_run(f"«{n}»")
        set_run_font(r, size=10, bold=True, color=ACCENT_SOFT)
    return p


def add_step(doc, title, action, wait, success):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.cell(0, 0)
    shade_cell(cell, CALLOUT_BG)
    set_cell_borders(cell, color="A8C4B8", sz="4")

    p0 = cell.paragraphs[0]
    p0.clear()
    set_paragraph_spacing(p0, after=3)
    r = p0.add_run(title)
    set_run_font(r, size=11, bold=True, color=ACCENT)

    for label, val in (("Действие", action), ("Ожидание", wait), ("Успех", success)):
        p = cell.add_paragraph()
        set_paragraph_spacing(p, after=2)
        r1 = p.add_run(f"{label}: ")
        set_run_font(r1, size=10, bold=True, color=MUTED)
        r2 = p.add_run(val)
        set_run_font(r2, size=10)

    add_p(doc, "", size=6, space_after=6)
    return table


def add_callout(doc, title: str, body: str, *, warn=False):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.cell(0, 0)
    shade_cell(cell, WARN_BG if warn else CALLOUT_BG)
    set_cell_borders(cell, color="B8A878" if warn else "A8C4B8", sz="6")
    p0 = cell.paragraphs[0]
    p0.clear()
    set_paragraph_spacing(p0, after=2)
    r = p0.add_run(title)
    set_run_font(r, size=10, bold=True, color=ACCENT if not warn else RGBColor(0x6B, 0x4E, 0x16))
    p1 = cell.add_paragraph()
    set_paragraph_spacing(p1, after=2)
    r2 = p1.add_run(body)
    set_run_font(r2, size=10)
    add_p(doc, "", size=4, space_after=6)


def add_fig(doc, path: Path, caption: str, width_cm=14.5):
    global FIG
    FIG += 1
    if not path.exists():
        add_p(doc, f"[Рисунок {FIG} — файл не найден: {path.name}]", italic=True, size=9, color=MUTED)
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_paragraph_spacing(p, before=8, after=2)
    run = p.add_run()
    run.add_picture(str(path), width=Cm(width_cm))

    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_paragraph_spacing(cap, after=12)
    r0 = cap.add_run(f"Рисунок {FIG}. ")
    set_run_font(r0, size=9, bold=True, color=ACCENT)
    r1 = cap.add_run(caption)
    set_run_font(r1, size=9, italic=True, color=MUTED)


def img(*names: str) -> Path:
    for n in names:
        for base in (REAL, SCH, LEGACY):
            p = base / n
            if p.exists():
                return p
    return REAL / names[0]


def add_table(doc, headers: list[str], rows: list[list[str]], *, col_widths: list[float] | None = None):
    global TBL
    TBL += 1
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True

    for j, h in enumerate(headers):
        cell = table.rows[0].cells[j]
        cell.text = ""
        p = cell.paragraphs[0]
        r = p.add_run(h)
        set_run_font(r, size=9, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))
        shade_cell(cell, TABLE_HDR_BG)
        set_cell_borders(cell, color="1B4D3E", sz="4")

    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = table.rows[i + 1].cells[j]
            cell.text = ""
            p = cell.paragraphs[0]
            r = p.add_run(val)
            set_run_font(r, size=9)
            if i % 2 == 1:
                shade_cell(cell, TABLE_ALT_BG)
            set_cell_borders(cell)

    if col_widths:
        for row in table.rows:
            for j, w in enumerate(col_widths):
                row.cells[j].width = Cm(w)

    add_p(doc, "", size=4, space_after=4)
    return table


def add_table_caption(doc, text: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_paragraph_spacing(p, before=2, after=8)
    r0 = p.add_run(f"Таблица {TBL}. ")
    set_run_font(r0, size=9, bold=True, color=ACCENT)
    r1 = p.add_run(text)
    set_run_font(r1, size=9, italic=True, color=MUTED)


def add_code(doc, text: str):
    table = doc.add_table(rows=1, cols=1)
    cell = table.cell(0, 0)
    shade_cell(cell, "F7F7F5")
    set_cell_borders(cell, color="D0D0CC", sz="4")
    lines = text.split("\n")
    for i, line in enumerate(lines):
        p = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
        if i == 0:
            p.clear()
        set_paragraph_spacing(p, after=0)
        r = p.add_run(line if line else " ")
        set_run_font(r, size=9, name="Consolas", color=INK)
    add_p(doc, "", size=4, space_after=6)


# ─── document sections ───────────────────────────────────────────────


def build_title(doc: Document):
    for _ in range(2):
        doc.add_paragraph()

    line = add_p(doc, "ПРОГРАММНОЕ ОБЕСПЕЧЕНИЕ", size=11, center=True, color=MUTED, space_after=4)
    add_bottom_border(line, color="1B4D3E", sz="18")

    add_p(doc, "ПО «ПОВИЛИКА»", bold=True, size=22, center=True, space_before=18, space_after=8, color=ACCENT)
    add_p(doc, "Техническая документация", bold=True, size=14, center=True, space_after=2, color=INK)
    add_p(doc, "и руководство пользователя", bold=True, size=14, center=True, space_after=18, color=INK)

    # meta card
    meta = doc.add_table(rows=4, cols=2)
    meta.alignment = WD_TABLE_ALIGNMENT.CENTER
    pairs = [
        ("Объект", "Учёт очагов повилики и подготовка полётного задания агродрона"),
        ("Контур", "съёмка → GeoTIFF → сервер → очаги → PDF + KML → опрыскивание"),
        ("Версия документа", "1.2"),
        ("Дата", "октябрь 2026"),
    ]
    for i, (k, v) in enumerate(pairs):
        c0, c1 = meta.rows[i].cells
        c0.text = ""
        c1.text = ""
        shade_cell(c0, TABLE_HDR_BG)
        set_cell_borders(c0, color="1B4D3E")
        set_cell_borders(c1, color="C5D0C8")
        p0 = c0.paragraphs[0]
        r0 = p0.add_run(k)
        set_run_font(r0, size=9, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))
        p1 = c1.paragraphs[0]
        r1 = p1.add_run(v)
        set_run_font(r1, size=9)
        c0.width = Cm(4.2)
        c1.width = Cm(11.5)

    add_p(doc, "", space_after=24)
    add_p(
        doc,
        "Документ описывает состав системы, развёртывание и работу до выдачи полётного "
        "задания (PDF + KML) для точечного опрыскивания агродроном.",
        italic=True,
        size=10,
        center=True,
        color=MUTED,
    )
    add_p(doc, "Пароли и секреты в текст не включаются — см. server/.env", size=9, center=True, color=MUTED, space_before=8)
    doc.add_page_break()


def build_toc(doc: Document):
    add_heading(doc, "Содержание", 1)
    add_lead(doc, "Структура документа: часть I — для администратора; часть II — для оператора и агронома.")

    entries = [
        ("Часть I. Техническая документация", True),
        ("1. Назначение и состав системы", False),
        ("2. Архитектура", False),
        ("3. Установка и запуск", False),
        ("4. Данные и форматы", False),
        ("5. Программные интерфейсы", False),
        ("6. Доступы и сопровождение", False),
        ("Часть II. Руководство пользователя", True),
        ("7. Общий рабочий цикл", False),
        ("8. Веб-карта", False),
        ("9. Программа загрузки снимков", False),
        ("10. Поиск очагов", False),
        ("11. Мобильное приложение и полётное задание", False),
        ("12. Типичные ошибки", False),
    ]
    for title, major in entries:
        if major:
            add_p(doc, title, bold=True, size=11, color=ACCENT, space_before=8, space_after=3)
        else:
            add_p(doc, f"    {title}", size=11, color=INK, space_after=2)
    doc.add_page_break()


def build_part_i(doc: Document):
    add_heading(doc, "Часть I. Техническая документация", 1)
    add_lead(doc, "Раздел для специалиста, разворачивающего и сопровождающего сервер.")

    # --- 1 ---
    add_heading(doc, "1. Назначение и состав системы", 2)
    add_p(
        doc,
        "ПО «Повилика» предназначено для хранения ортофотопланов, учёта очагов повилики (Cuscuta) "
        "и подготовки точечного опрыскивания с агродрона. Итоговый рабочий продукт для поля — "
        "полётное задание: PDF (технологическая карта) и файл KML с контурами зон обработки "
        "для загрузки в пульт дрона. Сырые кадры с БПЛА в систему не загружаются — на вход "
        "поступает готовый GeoTIFF.",
    )

    add_p(doc, "Состав поставки", bold=True, size=11, color=ACCENT, space_before=8)
    add_table(
        doc,
        ["Каталог", "Назначение"],
        [
            ["server/", "Docker Compose: PostGIS, GeoServer, webapi, nginx-шлюз"],
            ["web/", "Веб-карта (Leaflet): слои, шторка, popup, PDF-акт, выгрузка JSON"],
            ["tools/", "CLI/GUI загрузки снимков и поиска очагов"],
            ["app/", "Flutter-приложение «Повилика» (Android APK)"],
        ],
        col_widths=[3.5, 12.5],
    )
    add_table_caption(doc, "Состав дистрибутива")

    add_callout(
        doc,
        "Граница ответственности",
        "Съёмка и сшивка ортофото — вне ПО. Система принимает GeoTIFF, публикует слои, "
        "помогает найти и оконтурить очаги, считает объём раствора и отдаёт PDF + KML "
        "для пульта агродрона. Само опрыскивание выполняет пилот по загруженному заданию.",
    )

    # --- 2 ---
    add_heading(doc, "2. Архитектура", 2)
    add_fig(doc, img("e0_flow.png"), "Поток обработки данных от съёмки до полётного задания", width_cm=15.5)

    add_p(doc, "Логическая схема", bold=True, size=11, color=ACCENT, space_before=4)
    add_code(
        doc,
        "GeoTIFF  →  tools (GUI/CLI ingest)  →  диск surveys/\n"
        "                 ↓\n"
        "            GeoServer (workspace povilika)\n"
        "                 ↓\n"
        "         PostGIS: surveys · foci\n"
        "            ↙              ↘\n"
        "     веб :8088            APK «Повилика»\n"
        "                              ↓\n"
        "                     полётное задание PDF + KML\n"
        "                              ↓\n"
        "                     пульт агродрона → опрыскивание",
    )

    add_bullet(doc, "Файлы съёмок хранятся на диске сервера; GeoServer отдаёт тайлы и вектор.")
    add_bullet(doc, "Каталог съёмок — слой povilika:surveys; очаги — слой povilika:foci.")
    add_bullet(doc, "Чтение карт доступно без авторизации; запись очагов и PDF — под APP_USER.")
    add_bullet(doc, "Тяжёлые TIFF через интернет-туннель не гоняют (лимит порядка 100 МБ на запрос).")

    add_p(doc, "Сервисы Docker", bold=True, size=11, color=ACCENT, space_before=8)
    add_table(
        doc,
        ["Сервис", "Роль"],
        [
            ["postgis", "База: каталог surveys, геометрия foci"],
            ["geoserver", "Публикация растров и векторов, тайлы, WFS/WFS-T"],
            ["webapi", "REST: health, upload; вспомогательно PDF-акт"],
            ["gateway", "Nginx-шлюз (веб-статика + прокси API/GeoServer)"],
        ],
        col_widths=[3.5, 12.5],
    )
    add_table_caption(doc, "Контейнеры compose")

    # --- 3 ---
    add_heading(doc, "3. Установка и запуск", 2)
    add_p(
        doc,
        "Требования: Ubuntu Server 22.04+ (или аналог), Docker Engine с Compose, Python 3.9+, "
        "не менее 8 ГБ ОЗУ, свободное место под ортофотопланы (файлы часто 1–5 ГБ).",
    )

    add_p(doc, "Первичная настройка", bold=True, size=11, color=ACCENT, space_before=6)
    add_code(
        doc,
        "cd server\n"
        "cp .env.example .env          # задать пароли, DATA_DIR, PUBLIC_HOSTNAME\n"
        "./start.sh                    # или: docker compose up -d\n"
        "pip install -r ../tools/requirements.txt\n"
        "python3 ../tools/povilika_cli.py setup",
    )

    add_p(doc, "Проверка", bold=True, size=11, color=ACCENT, space_before=4)
    add_table(
        doc,
        ["Адрес", "Что должно открыться"],
        [
            ["http://127.0.0.1:8088/", "Веб-карта «Повилика»"],
            ["http://127.0.0.1:8080/geoserver/web/", "Админка GeoServer"],
        ],
        col_widths=[7.0, 9.0],
    )
    add_table_caption(doc, "Контрольные URL после запуска")

    add_fig(doc, img("04-env-kluchi.png"), "Параметры подключения задаются в server/.env", width_cm=13)
    add_callout(
        doc,
        "Важно",
        "Учётные данные администратора GeoServer и приложения хранятся только в server/.env. "
        "В отчёты и раздаточные материалы пароли не копируют.",
        warn=True,
    )

    # --- 4 ---
    add_heading(doc, "4. Данные и форматы", 2)
    add_p(
        doc,
        "Каталог на диске (при типичном DATA_DIR): surveys/<хозяйство>/<поле>/<дата>/raster|vector/. "
        "Публикация выполняется командой ingest или программой «Повилика — загрузка снимков».",
    )
    add_table(
        doc,
        ["Тип", "Формат", "Примечание"],
        [
            ["Растр", "GeoTIFF (.tif/.tiff)", "Предпочтительно Cloud-Optimized GeoTIFF (COG)"],
            ["Вектор очагов", "GeoPackage / Shapefile", "Либо ручное оконтуривание / автопоиск"],
            ["Полётное задание", "PDF + KML", "Техкарта и контуры зон для пульта агродрона"],
            ["Обмен очагами", "GeoJSON", "Кнопка «Скачать JSON» в вебе; также WFS"],
            ["Акт (по желанию)", "PDF", "Фитосанитарный бланк из APK или веба"],
        ],
        col_widths=[3.8, 4.8, 7.4],
    )
    add_table_caption(doc, "Поддерживаемые форматы")

    add_p(doc, "Рекомендуемое имя ортофотоплана: ДДММГГГГ_Поле_RGB.tif (пример: 18082026_Momynzhanov_RGB.tif).", italic=True, size=10)

    # --- 5 ---
    add_heading(doc, "5. Программные интерфейсы", 2)
    add_p(
        doc,
        "Клиенты читают каталог и очаги через стандартные сервисы GeoServer (WMS/TMS, WFS). "
        "Дополнительно шлюз отдаёт REST webapi для загрузки файлов и PDF.",
    )
    add_table(
        doc,
        ["Метод", "Путь", "Назначение"],
        [
            ["GET", "/api/health", "Проверка живости сервиса"],
            ["GET", "/api/config", "Публичные подсказки (workspace, basemap)"],
            ["POST", "/api/upload", "Загрузка TIFF/GPKG/SHP и публикация (APP_USER)"],
            ["—", "WFS povilika:foci", "Чтение/запись очагов (WFS-T под APP_USER)"],
            ["—", "WFS povilika:surveys", "Каталог опубликованных съёмок"],
            ["POST", "/api/report/act", "PDF-акт (вспомогательно; основное задание — в APK)"],
        ],
        col_widths=[2.2, 5.5, 8.3],
    )
    add_table_caption(doc, "Интерфейсы интеграции")

    add_p(
        doc,
        "Полётное задание PDF и KML формируются в мобильном приложении (локально на устройстве) "
        "по очагам слоя foci и введённым нормам расхода. KML содержит полигоны зон обработки "
        "для импорта в пульт агродрона.",
        size=10,
        color=MUTED,
    )

    # --- 6 ---
    add_heading(doc, "6. Доступы и сопровождение", 2)
    add_table(
        doc,
        ["Роль", "Права"],
        [
            ["Анонимный читатель", "Просмотр тайлов и каталога"],
            ["APP_USER", "WFS-T (очаги), загрузка через webapi; в APK — задание PDF+KML"],
            ["Администратор GeoServer", "Полная настройка слоёв и безопасности"],
        ],
        col_widths=[5.0, 11.0],
    )
    add_table_caption(doc, "Модель доступа")

    add_bullet(doc, "Резервное копирование: каталог DATA_DIR (снимки + postgis + geoserver_data).")
    add_bullet(doc, "Обновление GeoServer — смена GEOSERVER_VERSION в .env, затем pull и up сервиса.")
    add_bullet(doc, "Диагностика: docker compose ps в каталоге server/; логи контейнеров gateway, geoserver, webapi.")

    doc.add_page_break()


def build_part_ii(doc: Document):
    add_heading(doc, "Часть II. Руководство пользователя", 1)
    add_lead(doc, "Пошаговые сценарии для оператора ПК и агронома с мобильным приложением.")

    # --- 7 ---
    add_heading(doc, "7. Общий рабочий цикл", 2)
    add_fig(doc, img("e0_flow.png", "01_oblet.png"), "Этапы E1–E6 в повседневной работе", width_cm=15.5)

    steps_overview = [
        ("E1", "Аэрофотосъёмка", "Набор кадров с БПЛА"),
        ("E2", "Сшивка", "Один файл GeoTIFF"),
        ("E3", "Загрузка на сервер", "Программа «Повилика — загрузка снимков»"),
        ("E4", "Проверка", "Layer Preview в GeoServer (по необходимости)"),
        ("E5", "Поиск очагов", "Цветовая маска → кандидаты на карту"),
        ("E6", "Задание и обработка", "APK: очаги → PDF + KML → опрыскивание с дрона"),
    ]
    add_table(
        doc,
        ["Этап", "Суть", "Результат"],
        [[a, b, c] for a, b, c in steps_overview],
        col_widths=[2.0, 5.0, 9.0],
    )
    add_table_caption(doc, "Краткая карта этапов")

    add_p(
        doc,
        "E1–E2 выполняются вне интерфейса «Повилика». Цель цепочки — не «бумажный» отчёт, "
        "а готовое полётное задание: пилот загружает KML в пульт и выполняет точечное опрыскивание очагов.",
        italic=True,
        size=10,
        color=MUTED,
    )

    add_heading(doc, "7.1. Подготовка снимка (E1–E2)", 3)
    add_p(
        doc,
        "Плановый облёт с перекрытием кадров; сшивка в Metashape, Pix4D или аналоге. "
        "На выходе — ортофотоплан GeoTIFF (желательно COG). Имя файла удобно задавать как ДДММГГГГ_Поле_RGB.tif.",
    )
    add_fig(doc, img("01_oblet.png"), "Схема: аэрофотосъёмка", width_cm=11)
    add_fig(doc, img("02_stitch.png"), "Схема: сшивка в GeoTIFF", width_cm=11)

    # --- 8 ---
    add_heading(doc, "8. Веб-карта", 2)
    add_p(
        doc,
        "Адрес на сервере: http://127.0.0.1:8088/ (из сети — IP сервера, если порт открыт). "
        "Карта занимает основную площадь экрана; слева — панель управления.",
    )
    add_fig(doc, img("01-web-karta.png"), "Веб-карта: ортофото и очаги", width_cm=15)
    add_fig(doc, img("02-web-spisok.png"), "Панель съёмок и список слоёв", width_cm=14)

    add_btn(
        doc,
        "Подложка OSM / Esri",
        "Обновить",
        "Включить шторку",
        "Скачать JSON",
        "Загрузить и опубликовать",
    )

    add_bullet(doc, "Включите съёмку в списке — на карте появится ортофото.")
    add_bullet(doc, "Клик по очагу открывает popup: координаты, площадь, дата.")
    add_bullet(doc, "Шторка сравнивает два растра (левый / правый слой).")
    add_bullet(doc, "«Скачать JSON» — выгрузка выбранных очагов для внешних систем.")
    add_bullet(doc, "Блок «Загрузка файла» — только из локальной сети / с сервера, не через туннель для гигабайтных TIFF.")
    add_p(
        doc,
        "Полётное задание (PDF + KML) готовят в мобильном приложении — см. раздел 11. "
        "В вебе при необходимости можно дополнительно сформировать PDF-акт.",
        size=10,
        color=MUTED,
    )

    # --- 9 ---
    add_heading(doc, "9. Программа загрузки снимков", 2)
    add_p(
        doc,
        "Запуск: tools/povilika_gui.py или ярлык «Повилика — загрузка снимков». "
        "Вкладки: «Загрузка» и «Опубликованные».",
    )

    add_heading(doc, "9.1. Вкладка «Загрузка»", 3)
    add_fig(doc, img("e3_01_upload_tab.png"), "Окно загрузки, вкладка «Загрузка»")
    add_btn(
        doc,
        "Выбрать папку…",
        "Добавить файлы…",
        "Убрать выбранные",
        "Хозяйство / район",
        "Перезаписывать уже загруженные",
        "Удалять с исходного диска",
        "Загрузить",
    )
    add_step(
        doc,
        "Шаг 1. Добавить снимки",
        "«Выбрать папку…» или «Добавить файлы…» — указать GeoTIFF.",
        "Строки в таблице (Файл / Размер / Поле / Дата / Статус).",
        "Статус «ожидает»; подсказка: двойной щелчок — правка поля и даты.",
    )
    add_step(
        doc,
        "Шаг 2. Хозяйство и режим",
        "Заполнить «Хозяйство / район»; при необходимости включить перезапись / удаление исходников.",
        "—",
        "Параметры отображаются в интерфейсе.",
    )

    add_heading(doc, "9.2. Правка поля и даты", 3)
    add_fig(doc, img("e3_03_edit_dialog.png"), "Диалог: поле / участок и дата", width_cm=10)
    add_step(
        doc,
        "Шаг 3. Двойной щелчок по строке",
        "Ввести «Поле / участок» и «Дата (ГГГГ-ММ-ДД)» → «Сохранить».",
        "Диалог закрывается.",
        "В таблице обновлены колонки «Поле» и «Дата».",
    )

    add_heading(doc, "9.3. Если сервер не отвечает", 3)
    add_fig(doc, img("e3_04_server_banner.png"), "Баннер недоступности GeoServer", width_cm=14)
    add_step(
        doc,
        "Шаг 4. Запуск сервера",
        "Нажать «Запустить сервер».",
        "Текст «Запускаю сервер… (до 2 минут)».",
        "Баннер исчезает; доступны загрузка и вкладка «Опубликованные».",
    )

    add_heading(doc, "9.4. Публикация", 3)
    add_step(
        doc,
        "Шаг 5. Загрузить",
        "Нажать «Загрузить».",
        "Прогресс-бар и лог внизу окна.",
        "Статус строк → «загружен»; сообщение о числе опубликованных файлов.",
    )

    add_heading(doc, "9.5. Вкладка «Опубликованные»", 3)
    add_fig(doc, img("e3_02_published_tab.png"), "Список опубликованных съёмок")
    add_btn(doc, "Обновить", "Посмотреть на карте", "Найти очаги…", "Снять с публикации")
    add_step(
        doc,
        "Шаг 6. Проверить",
        "«Опубликованные» → «Обновить» → выбрать строку → «Посмотреть на карте» или «Найти очаги…».",
        "Откроется превью или окно поиска очагов.",
        "Съёмка видна в списке и на превью.",
    )
    add_p(doc, "«Снять с публикации» удаляет слой с сервера — действие необратимо для публикации.", italic=True, size=10)
    add_p(doc, "Результат: растр в workspace povilika и запись в каталоге съёмок.", bold=True, size=10, color=ACCENT)

    # --- 10 optional geoserver check ---
    add_heading(doc, "9.6. Проверка в GeoServer (по необходимости)", 3)
    add_p(
        doc,
        "Админка: http://<сервер>:8080/geoserver/web/. Учётная запись — из .env "
        "(GEOSERVER_ADMIN_USER / GEOSERVER_ADMIN_PASSWORD). Обычная публикация через GUI/CLI "
        "админку не требует; раздел — для контроля.",
    )
    add_fig(doc, img("e4_01_geoserver_login.png", "03-geoserver-vhod.png"), "Вход в GeoServer", width_cm=12)
    add_fig(doc, img("e4_02_workspaces_povilika.png"), "Workspace povilika", width_cm=13)
    add_fig(doc, img("e4_04_layer_openlayers.png"), "OpenLayers-превью ортофотоплана", width_cm=13)
    add_fig(doc, img("e4_05_foci_preview.png"), "Слой очагов foci поверх ортофото", width_cm=13)

    # --- 10 detect ---
    add_heading(doc, "10. Поиск очагов", 2)
    add_p(
        doc,
        "Открывается из «Опубликованные» → «Найти очаги…». "
        "Заголовок: «Поиск очагов — <хозяйство> / <поле> / <дата>». "
        "Красным подсвечиваются пиксели, похожие по цвету на повилику; кисть уточняет маску.",
    )
    add_fig(doc, img("e5_01_detect.png"), "Окно поиска очагов: превью и чувствительность")
    add_btn(
        doc,
        "Чувствительность",
        "Сбросить ручные правки",
        "Рассчитать очаги",
        "Отправить в приложение",
        "Заливать дыры внутри очагов",
    )
    add_p(
        doc,
        "Подсказки в окне: «Красным — пиксели, похожие на повилику по цвету.» "
        "«Кисть: левая кнопка — добавить, правая — стереть».",
        italic=True,
        size=10,
        color=MUTED,
    )
    add_step(
        doc,
        "Шаг 1. Чувствительность",
        "Ползунок 0–100 (часто удобно 55–65); при необходимости правка маски ЛКМ/ПКМ.",
        "Красная маска обновляется.",
        "Зоны соответствуют подозрительным пикселям; лишнее стёрто.",
    )
    add_step(
        doc,
        "Шаг 2. Расчёт",
        "«Рассчитать очаги».",
        "«Идёт расчёт…», затем число и площадь.",
        "Например: «Найдено очагов: N, площадь X.XXX га»; активна «Отправить в приложение».",
    )
    add_fig(doc, img("e5_02_detect_result.png"), "Результат расчёта: число очагов и площадь")
    add_step(
        doc,
        "Шаг 3. Отправка",
        "«Отправить в приложение» → подтвердить.",
        "Запись кандидатов в foci (автоматические очаги этой съёмки заменяются).",
        "В APK на карте появляются автоматические очаги; ручные не затрагиваются.",
    )
    add_p(doc, "Результат: автоматические кандидаты очагов на сервере для выбранной съёмки.", bold=True, size=10, color=ACCENT)

    # --- 11 app ---
    add_heading(doc, "11. Мобильное приложение и полётное задание", 2)
    add_p(
        doc,
        "Установка: povilika.apk (сборка app/). В настройках — адрес GeoServer "
        "(с путём /geoserver) и учётные данные APP_USER / APP_PASSWORD. "
        "В списке «Карты» только опубликованные съёмки. "
        "Главный сценарий после оконтуривания очагов — сформировать полётное задание "
        "и передать KML пилоту агродрона для точечного опрыскивания.",
    )

    add_heading(doc, "11.1. Список «Карты»", 3)
    add_fig(doc, img("e6_01_maps.png"), "Экран «Карты»", width_cm=7.5)
    add_step(
        doc,
        "Шаг 1. Открыть съёмку",
        "«Карты» → выбрать дату / поле.",
        "Загрузка карты.",
        "Ортофото и очаги (если есть).",
    )

    add_heading(doc, "11.2. Оконтуривание очагов", 3)
    add_fig(doc, img("e6_02_map.png"), "Карта и кнопки оконтуривания", width_cm=7.5)
    add_btn(doc, "Оконтурить очаг", "Сохранить")
    add_step(
        doc,
        "Шаг 2. Контур вручную",
        "«Оконтурить очаг» → точки контура → «Сохранить».",
        "«Очаг сохранён: … га».",
        "Новый очаг на карте; тип — «Оконтурен вручную». Лишние автоматические очаги удаляют нажатием.",
    )
    add_fig(doc, img("e6_03_foci_list.png"), "Список очагов: площадь и источник", width_cm=7.5)
    add_p(
        doc,
        "Именно по этим контурам потом считается площадь обработки и строится KML. "
        "Перед заданием стоит проверить список: убрать лишнее, добавить пропущенное.",
        size=10,
        color=MUTED,
    )

    add_heading(doc, "11.3. Полётное задание: нормы, PDF и KML", 3)
    add_fig(doc, img("e6_04_reports.png", "06_app_reports.png"), "Экран отчётов: блок полётного задания", width_cm=7.5)
    add_btn(
        doc,
        "Норма расхода рабочего раствора (л/га)",
        "Норма расхода препарата (л/га, необязательно)",
        "Просмотр / печать задания PDF",
        "Отправить задание PDF + KML",
    )
    add_p(
        doc,
        "На экране «Отчёты» в блоке «Полётное задание БПЛА» указывают норму расхода рабочего "
        "раствора (л/га). Приложение считает объём: норма × суммарная площадь очагов (га). "
        "Если задана норма препарата — отдельно показывается объём препарата.",
    )
    add_table(
        doc,
        ["Параметр", "Смысл"],
        [
            ["Норма раствора, л/га", "Сколько рабочего раствора на гектар очагов"],
            ["Объём раствора, л", "Норма × сумма площадей очагов"],
            ["Норма препарата, л/га", "По желанию; для расчёта объёма препарата"],
            ["PDF задания", "Технологическая карта: параметры, карта-схема, таблица очагов"],
            ["KML", "Полигоны зон обработки для импорта в пульт агродрона"],
        ],
        col_widths=[5.0, 11.0],
    )
    add_table_caption(doc, "Состав полётного задания")

    add_step(
        doc,
        "Шаг 3. Сформировать задание",
        "Открыть «Отчёты» → ввести норму раствора (и при необходимости препарата) → "
        "«Просмотр / печать задания PDF» или «Отправить задание PDF + KML».",
        "Генерация файлов на телефоне.",
        "Получены PDF и KML (имя вида zadanie_<слой>_<дата_время>).",
    )
    add_p(
        doc,
        "В PDF: заголовок «Полётное задание БПЛА», технологическая карта точечного опрыскивания, "
        "нормы и объёмы, карта-схема зон, таблица очагов. В KML: полигоны каждого очага "
        "(координаты контура) с подписью площади — этот файл загружают в пульт агродрона.",
        size=10,
        color=MUTED,
    )

    add_heading(doc, "11.4. Загрузка в пульт и опрыскивание", 3)
    add_p(
        doc,
        "После «Отправить задание PDF + KML» файлы передают пилоту (мессенджер, почта, кабель). "
        "Дальнейшие действия — вне приложения «Повилика», на стороне пульта БПЛА:",
    )
    add_bullet(doc, "Импортировать KML в ПО пульта агродрона (поддержка KML/полигонов).")
    add_bullet(doc, "По PDF сверить хозяйство, поле, суммарную площадь и расчётный объём раствора.")
    add_bullet(doc, "Приготовить рабочий раствор по рассчитанному объёму (л).")
    add_bullet(doc, "Выполнить точечное опрыскивание по контурам очагов из KML (не сплошная обработка поля).")
    add_bullet(doc, "При необходимости сохранить PDF задания в журнале работ хозяйства.")
    add_callout(
        doc,
        "Итог цепочки",
        "Съёмка → публикация → очаги на карте → PDF + KML → полёт агродрона с точечной обработкой. "
        "Без KML пилот не получает геопривязанные зоны опрыскивания из системы.",
    )
    add_p(
        doc,
        "Результат этапа: готовое полётное задание и выполненная (или переданная пилоту) обработка очагов.",
        bold=True,
        size=10,
        color=ACCENT,
    )

    add_heading(doc, "11.5. Акт обследования (по желанию)", 3)
    add_p(
        doc,
        "Отдельно от полётного задания в «Отчётах» можно сформировать PDF «Акт фитосанитарного "
        "обследования» (кнопки «… акта …»). Это вспомогательный бланк для оформления, "
        "не заменяет KML и не нужен для опрыскивания.",
        size=10,
    )

    # --- 12 ---
    add_heading(doc, "12. Типичные ошибки", 2)
    errors = [
        (
            "Съёмки нет в «Картах» / на вебе",
            "Проверить загрузку (статус «загружен»), «Опубликованные» → «Обновить», адрес сервера в APK с /geoserver.",
        ),
        (
            "Нет очагов на карте",
            "Выполнить поиск очагов и «Отправить в приложение» либо оконтурить вручную в APK.",
        ),
        (
            "Не формируется задание / KML",
            "Должен быть хотя бы один очаг; указана норма расхода рабочего раствора (л/га).",
        ),
        (
            "KML не открывается в пульте",
            "Убедиться, что пульт принимает KML с полигонами; передать именно .kml из пары «PDF + KML», не только PDF.",
        ),
        (
            "Сервер не отвечает",
            "В GUI — «Запустить сервер»; на машине сервера — docker compose ps.",
        ),
        (
            "Не ставится APK",
            "Разрешить установку из неизвестных источников; актуальная сборка; свободное место на устройстве.",
        ),
    ]
    for title, body in errors:
        add_p(doc, title, bold=True, size=11, color=ACCENT, space_after=2, space_before=4)
        add_p(doc, body, size=10, space_after=6)

    add_heading(doc, "Заключение", 2)
    add_p(
        doc,
        "Рабочий минимум: опубликовать GeoTIFF → проверить очаги в APK (найти или оконтурить) → "
        "ввести норму раствора → отправить задание PDF + KML → загрузить KML в пульт и опрыскать очаги. "
        "Параметры сервера и секреты — только в server/.env.",
    )


def build() -> Path:
    global FIG, TBL
    FIG = 0
    TBL = 0

    doc = Document()
    configure_styles(doc)
    setup_header_footer(doc)

    build_title(doc)
    build_toc(doc)
    build_part_i(doc)
    build_part_ii(doc)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    try:
        DESKTOP.parent.mkdir(parents=True, exist_ok=True)
        doc.save(DESKTOP)
    except Exception as e:
        print("desktop copy skip:", e)
    print("wrote", OUT, "figures", FIG, "tables", TBL)
    return OUT


if __name__ == "__main__":
    build()
