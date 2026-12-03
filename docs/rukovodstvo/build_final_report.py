#!/usr/bin/env python3
"""Заключительный отчёт по теме исследования «Повилика».

Задачи 4 и 5 (январь 2026 — до 1 ноября 2026):
- методика мониторинга и защиты с БПЛА и биосредствами;
- модуль наземной верификации, выбор RGB, дифференцированное внесение.
"""
from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent
REAL = ROOT / "screens" / "real"
SCH = ROOT / "screens"
OUT = ROOT / "Заключительный_Отчет_повилика.docx"
DESKTOP = Path.home() / "Desktop" / "Заключительный_Отчет_повилика.docx"

INK = RGBColor(0x1A, 0x1A, 0x1A)
MUTED = RGBColor(0x4A, 0x55, 0x4A)
ACCENT = RGBColor(0x1B, 0x4D, 0x3E)
TABLE_HDR = "1B4D3E"
TABLE_ALT = "F3F6F4"
CALLOUT = "E8F0EC"

FIG = 0
TBL = 0


def set_run_font(run, size=12, bold=False, italic=False, color=None, name="Times New Roman"):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run._element.rPr.rFonts.set(qn("w:cs"), name)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = color or INK


def shade_cell(cell, hex_color: str):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), hex_color)
    shd.set(qn("w:val"), "clear")
    tcPr.append(shd)


def set_cell_borders(cell, color="C5D0C8", sz="4"):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    borders = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), sz)
        el.set(qn("w:color"), color)
        borders.append(el)
    tcPr.append(borders)


def add_bottom_border(paragraph, color="1B4D3E", sz="12"):
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), sz)
    bottom.set(qn("w:space"), "6")
    bottom.set(qn("w:color"), color)
    pBdr.append(bottom)
    pPr.append(pBdr)


def add_page_number(paragraph):
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    sep = OxmlElement("w:fldChar")
    sep.set(qn("w:fldCharType"), "separate")
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(begin)
    run._r.append(instr)
    run._r.append(sep)
    run._r.append(end)
    set_run_font(run, size=9, color=MUTED)


def configure(doc: Document):
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal.font.color.rgb = INK
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    pf = normal.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    pf.first_line_indent = Cm(1.25)
    pf.space_after = Pt(0)
    pf.space_before = Pt(0)

    for level, size in ((1, 14), (2, 13), (3, 12)):
        try:
            h = doc.styles[f"Heading {level}"]
        except KeyError:
            continue
        h.font.name = "Times New Roman"
        h.font.size = Pt(size)
        h.font.bold = True
        h.font.color.rgb = ACCENT
        h._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        h.paragraph_format.first_line_indent = Cm(0)
        h.paragraph_format.space_before = Pt(12)
        h.paragraph_format.space_after = Pt(6)
        h.paragraph_format.line_spacing = 1.15


def setup_sections(doc: Document):
    for i, section in enumerate(doc.sections):
        section.top_margin = Cm(2)
        section.bottom_margin = Cm(2)
        section.left_margin = Cm(3)
        section.right_margin = Cm(1.5)
        section.different_first_page_header_footer = i == 0

        for p in section.first_page_header.paragraphs:
            p.clear()
        for p in section.first_page_footer.paragraphs:
            p.clear()

        hp = section.header.paragraphs[0]
        hp.clear()
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        hp.paragraph_format.first_line_indent = Cm(0)
        r = hp.add_run("Заключительный отчёт · повилика полевая · БПЛА")
        set_run_font(r, size=8, italic=True, color=MUTED)
        add_bottom_border(hp, color="C5D0C8", sz="6")

        fp = section.footer.paragraphs[0]
        fp.clear()
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        fp.paragraph_format.first_line_indent = Cm(0)
        r1 = fp.add_run("—  ")
        set_run_font(r1, size=9, color=MUTED)
        add_page_number(fp)
        r2 = fp.add_run("  —")
        set_run_font(r2, size=9, color=MUTED)


def add_h(doc, text, level=1):
    p = doc.add_heading(text, level=level)
    for run in p.runs:
        set_run_font(run, size={1: 14, 2: 13, 3: 12}[level], bold=True, color=ACCENT)
    p.paragraph_format.first_line_indent = Cm(0)
    if level == 1:
        add_bottom_border(p, sz="10")
    return p


def add_p(
    doc,
    text,
    *,
    bold=False,
    italic=False,
    size=12,
    center=False,
    indent=True,
    space_after=0,
    color=None,
):
    p = doc.add_paragraph()
    if center:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
    elif not indent:
        p.paragraph_format.first_line_indent = Cm(0)
    else:
        p.paragraph_format.first_line_indent = Cm(1.25)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    run = p.add_run(text)
    set_run_font(run, size=size, bold=bold, italic=italic, color=color)
    return p


def add_bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.left_indent = Cm(1.0)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    p.paragraph_format.space_after = Pt(2)
    if p.runs:
        p.runs[0].text = text
        set_run_font(p.runs[0], size=12)
    else:
        set_run_font(p.add_run(text), size=12)
    return p


def add_numbered(doc, text):
    p = doc.add_paragraph(style="List Number")
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.left_indent = Cm(1.0)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    p.paragraph_format.space_after = Pt(2)
    if p.runs:
        p.runs[0].text = text
        set_run_font(p.runs[0], size=12)
    else:
        set_run_font(p.add_run(text), size=12)
    return p


def add_table(doc, headers, rows, widths=None):
    global TBL
    TBL += 1
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, h in enumerate(headers):
        cell = table.rows[0].cells[j]
        cell.text = ""
        p = cell.paragraphs[0]
        p.paragraph_format.first_line_indent = Cm(0)
        r = p.add_run(h)
        set_run_font(r, size=10, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))
        shade_cell(cell, TABLE_HDR)
        set_cell_borders(cell, color="1B4D3E")
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = table.rows[i + 1].cells[j]
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.first_line_indent = Cm(0)
            set_run_font(p.add_run(val), size=10)
            if i % 2:
                shade_cell(cell, TABLE_ALT)
            set_cell_borders(cell)
    if widths:
        for row in table.rows:
            for j, w in enumerate(widths):
                row.cells[j].width = Cm(w)
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.first_line_indent = Cm(0)
    cap.paragraph_format.space_before = Pt(4)
    cap.paragraph_format.space_after = Pt(10)
    r0 = cap.add_run(f"Таблица {TBL}. ")
    set_run_font(r0, size=10, bold=True, color=ACCENT)
    return table, cap


def caption_table(cap, text: str):
    set_run_font(cap.add_run(text), size=10, italic=True, color=MUTED)


def add_callout(doc, title, body):
    table = doc.add_table(rows=1, cols=1)
    cell = table.cell(0, 0)
    shade_cell(cell, CALLOUT)
    set_cell_borders(cell, color="A8C4B8", sz="6")
    p0 = cell.paragraphs[0]
    p0.clear()
    p0.paragraph_format.first_line_indent = Cm(0)
    set_run_font(p0.add_run(title), size=11, bold=True, color=ACCENT)
    p1 = cell.add_paragraph()
    p1.paragraph_format.first_line_indent = Cm(0)
    set_run_font(p1.add_run(body), size=11)
    spacer = doc.add_paragraph()
    spacer.paragraph_format.first_line_indent = Cm(0)
    spacer.paragraph_format.space_after = Pt(6)


def img(*names: str) -> Path:
    for n in names:
        for base in (REAL, SCH, ROOT):
            p = base / n
            if p.exists():
                return p
    return REAL / names[0]


def add_fig(doc, path: Path, caption: str, width_cm=14.0):
    global FIG
    FIG += 1
    if not path.exists():
        add_p(
            doc,
            f"[Рисунок {FIG} — файл не найден: {path.name}]",
            italic=True,
            size=10,
            indent=False,
            color=MUTED,
        )
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(str(path), width=Cm(width_cm))
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.first_line_indent = Cm(0)
    cap.paragraph_format.space_after = Pt(10)
    set_run_font(cap.add_run(f"Рисунок {FIG}. "), size=10, bold=True, color=ACCENT)
    set_run_font(cap.add_run(caption), size=10, italic=True, color=MUTED)


# ─── document parts ──────────────────────────────────────────────────


def build_title(doc):
    for _ in range(2):
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0)

    add_p(doc, "ЗАКЛЮЧИТЕЛЬНЫЙ ОТЧЁТ", bold=True, size=12, center=True, indent=False, color=MUTED)
    line = add_p(doc, "", indent=False)
    add_bottom_border(line, sz="18")

    add_p(
        doc,
        "по теме исследования",
        size=12,
        center=True,
        indent=False,
        color=MUTED,
    )
    add_p(
        doc,
        "ФИТОСАНИТАРНЫЙ МОНИТОРИНГ И ЗАЩИТА ОТ ПОВИЛИКИ ПОЛЕВОЙ",
        bold=True,
        size=15,
        center=True,
        indent=False,
        color=ACCENT,
    )
    add_p(
        doc,
        "с использованием БПЛА, наземной верификации данных",
        bold=True,
        size=12,
        center=True,
        indent=False,
    )
    add_p(
        doc,
        "и дифференцированного внесения биологических средств",
        bold=True,
        size=12,
        center=True,
        indent=False,
    )

    add_p(doc, "", indent=False, space_after=10)

    meta = doc.add_table(rows=5, cols=2)
    meta.alignment = WD_TABLE_ALIGNMENT.CENTER
    pairs = [
        ("Объект", "Повилика полевая (Cuscuta campestris Yunck.)"),
        ("Период", "январь 2026 г. — до 1 ноября 2026 г."),
        ("Задача 4", "Методики мониторинга и защиты (БПЛА + биосредства)"),
        ("Задача 5", "Модуль наземной верификации; методика дифф. внесения"),
        ("Версия", "1.0 · октябрь 2026 г."),
    ]
    for i, (k, v) in enumerate(pairs):
        c0, c1 = meta.rows[i].cells
        c0.text = ""
        c1.text = ""
        shade_cell(c0, TABLE_HDR)
        set_cell_borders(c0, "1B4D3E")
        set_cell_borders(c1)
        p0 = c0.paragraphs[0]
        p0.paragraph_format.first_line_indent = Cm(0)
        set_run_font(p0.add_run(k), size=10, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))
        p1 = c1.paragraphs[0]
        p1.paragraph_format.first_line_indent = Cm(0)
        set_run_font(p1.add_run(v), size=10)
        c0.width = Cm(4.0)
        c1.width = Cm(11.5)

    add_p(doc, "", indent=False, space_after=16)
    add_p(
        doc,
        "В отчёте обобщены результаты разработки методик и программного модуля "
        "для наземной верификации данных БПЛА и дифференцированного внесения "
        "биопрепаратов и биоагентов.",
        italic=True,
        size=11,
        center=True,
        indent=False,
        color=MUTED,
    )
    doc.add_page_break()


def build_toc(doc):
    add_h(doc, "Содержание", 1)
    items = [
        "1. Введение",
        "2. Задача 5. Наземная верификация и дифференцированное внесение",
        "    2.1. Цель и ожидаемый результат",
        "    2.2. Программный модуль наземной верификации",
        "    2.3. Эталонные классы и обучение",
        "    2.4. Обоснование выбора RGB-съёмки",
        "    2.5. Методика дифференцированного внесения биопрепаратов и фитофагов",
        "3. Задача 4. Методики мониторинга и защитных мероприятий",
        "    3.1. Цель и ожидаемый результат",
        "    3.2. Методика фитосанитарного мониторинга с БПЛА (RGB)",
        "    3.3. Методика защитных мероприятий (БПЛА + биологические средства)",
        "    3.4. Показатели учёта",
        "4. Обобщение результатов исследования",
        "5. Заключение",
    ]
    for it in items:
        add_p(doc, it, indent=False, size=12, space_after=2)
    doc.add_page_break()


def build_intro(doc):
    add_h(doc, "1. Введение", 1)
    add_p(
        doc,
        "Исследование направлено на совершенствование фитосанитарного контроля "
        "повилики полевой (Cuscuta campestris Yunck.) с опорой на беспилотные "
        "летательные аппараты и биологические средства защиты. Ключевая идея — "
        "не обрабатывать поле сплошь, а выявлять очаги паразита и вносить "
        "биопрепараты и биоагентов (включая фитофагов) дифференцированно, "
        "только в целевые зоны.",
    )
    add_p(
        doc,
        "Логика работы выстроена так: сначала наземная верификация данных съёмки "
        "формирует эталон и позволяет выбрать рабочий тип камеры (RGB); затем "
        "по RGB-ортофотопланам ведётся мониторинг очагов; по контурам очагов "
        "готовится полётное задание для точечного внесения средств с агродрона. "
        "Веб-карта используется в офисе для просмотра опубликованных слоёв "
        "и анализа результатов, без претензии на основной полевой инструмент.",
    )
    add_fig(
        doc,
        img("e0_flow.png"),
        "Общая схема: съёмка → верификация / учёт очагов → полётное задание → обработка",
        width_cm=15.0,
    )


def build_task5(doc):
    add_h(doc, "2. Задача 5. Наземная верификация и дифференцированное внесение", 1)

    add_h(doc, "2.1. Цель и ожидаемый результат", 2)
    add_p(
        doc,
        "Задача 5 (срок: январь 2026 г. — до 1 ноября 2026 г.): разработать "
        "программный модуль (мобильное приложение) для наземной верификации данных, "
        "полученных с БПЛА, с целью дифференцированного внесения биопрепаратов "
        "и фитофагов; выполнить обобщение результатов исследования и подготовить "
        "заключительный отчёт.",
    )
    add_callout(
        doc,
        "Ожидаемый результат задачи 5",
        "Разработан программный модуль для наземной верификации данных. "
        "Разработана методика дифференцированного внесения биопрепаратов и биоагентов.",
    )

    add_h(doc, "2.2. Программный модуль наземной верификации", 2)
    add_p(
        doc,
        "Модуль предназначен для полевой работы специалиста с ортофотопланом "
        "и координатной привязкой. На карте фиксируют наземные точки (эталонные "
        "пробы), относя их к одному из трёх классов поверхности:",
    )
    add_bullet(doc, "повилика (целевой объект — поражение Cuscuta);")
    add_bullet(doc, "здоровое растение (фон культуры / хозяина без паразита);")
    add_bullet(doc, "сухое / нецелевое (сухая растительность, почва и сходные объекты, "
                    "часто дающие ложные срабатывания на снимке).")
    add_p(
        doc,
        "Такая разметка нужна не для «красивой карты», а для аналитики: набор "
        "точек становится обучающей и проверочной выборкой при сравнении каналов "
        "съёмки и настройке алгоритмов выделения очагов. В офисе те же "
        "опубликованные слои при необходимости просматривают на веб-карте "
        "для сводного анализа.",
    )
    add_fig(
        doc,
        img("e6_02_map.png"),
        "Полевая работа с картой съёмки: оконтуривание и уточнение очагов",
        width_cm=7.5,
    )
    add_fig(
        doc,
        img("e6_03_foci_list.png"),
        "Учёт выделенных зон: площадь и источник фиксации",
        width_cm=7.5,
    )

    add_h(doc, "2.3. Эталонные классы и обучение", 2)
    add_p(
        doc,
        "По наземным точкам формируют эталон: для каждого класса известны "
        "координаты и визуальный контекст на ортофото. Эталон используют:",
    )
    add_numbered(doc, "для обучения и калибровки моделей / пороговых правил выделения повилики;")
    add_numbered(
        doc,
        "для независимой проверки: какая камера и какой тип съёмки точнее "
        "отделяет повилику от здоровой культуры и от «сухого» фона;",
    )
    add_numbered(
        doc,
        "для снижения ложных контуров при последующем автоматическом поиске очагов.",
    )
    _, cap = add_table(
        doc,
        ["Класс", "Смысл для анализа", "Риск без эталона"],
        [
            ["Повилика", "Целевые пиксели / зоны паразита", "Пропуск очагов"],
            ["Здоровое", "Фон культуры без Cuscuta", "Ложное включение зелени"],
            ["Сухое", "Сухая трава, почва и т.п.", "Ложные «жёлтые» пятна"],
        ],
        widths=[3.5, 6.5, 5.5],
    )
    caption_table(cap, "Эталонные классы наземной верификации")

    add_h(doc, "2.4. Обоснование выбора RGB-съёмки", 2)
    add_p(
        doc,
        "Сравнение данных разных камер с эталонными точками показало, что для "
        "задачи выявления повилики полевой в принятых условиях съёмки наиболее "
        "устойчиво и практически удобно работает RGB-канал. Мультиспектральные "
        "и иные варианты не дали преимуществ, достаточных для смены рабочего "
        "контура мониторинга: RGB обеспечивает различимость характерной окраски "
        "паразита, совместим с построением ортофотоплана и с последующим "
        "автоматическим / ручным оконтуриванием очагов.",
    )
    add_p(
        doc,
        "На этом основании в дальнейших методиках мониторинга и защиты "
        "(задача 4) в качестве входного растра принят RGB GeoTIFF.",
    )
    add_fig(doc, img("01_oblet.png"), "Аэрофотосъёмка участка БПЛА", width_cm=11)
    add_fig(doc, img("02_stitch.png"), "Сшивка кадров в RGB-ортофотоплан (GeoTIFF)", width_cm=11)

    add_h(doc, "2.5. Методика дифференцированного внесения биопрепаратов и фитофагов", 2)
    add_p(
        doc,
        "Дифференцированное внесение означает обработку только зон, где по "
        "результатам верификации и оконтуривания подтверждено наличие повилики "
        "(и при необходимости — технологический буфер вокруг контура). "
        "Здоровые и «сухие» участки эталона в зоны внесения не включают.",
    )
    add_p(doc, "Порядок:", indent=False)
    add_numbered(doc, "получить контуры целевых очагов (после мониторинга на RGB);")
    add_numbered(
        doc,
        "выбрать биологическое средство и/или биоагента (фитофага) в соответствии "
        "с регламентом применения и задачей локального подавления повилики;",
    )
    add_numbered(
        doc,
        "задать норму расхода рабочего раствора (л/га) и при необходимости "
        "норму препарата; рассчитать объём по суммарной площади очагов;",
    )
    add_numbered(
        doc,
        "сформировать полётное задание: PDF (технологическая карта) и KML "
        "(полигоны зон для пульта агродрона);",
    )
    add_numbered(
        doc,
        "выполнить точечное внесение с БПЛА по KML; зафиксировать факт обработки "
        "и при необходимости оценить эффект повторной съёмкой / осмотром.",
    )
    add_fig(
        doc,
        img("e6_04_reports.png"),
        "Подготовка полётного задания: нормы расхода, PDF и KML для дифференцированного внесения",
        width_cm=8.0,
    )
    add_callout(
        doc,
        "Принцип задачи 5",
        "Верификация задаёт эталон и выбор RGB; дифференцирование задаёт правило "
        "«вносить биопрепараты и фитофагов только в целевые зоны очагов». "
        "Регламент мониторинга и опрыскивания на RGB раскрыт в задаче 4.",
    )


def build_task4(doc):
    add_h(doc, "3. Задача 4. Методики мониторинга и защитных мероприятий", 1)

    add_h(doc, "3.1. Цель и ожидаемый результат", 2)
    add_p(
        doc,
        "Задача 4 (срок: январь 2026 г. — до 1 ноября 2026 г.): разработать "
        "методики проведения фитосанитарного мониторинга и защитных мероприятий "
        "против повилики полевой с использованием БПЛА и биологических средств.",
    )
    add_callout(
        doc,
        "Ожидаемый результат задачи 4",
        "Разработаны методики фитосанитарного мониторинга и защитных мероприятий "
        "против повилики полевой с использованием БПЛА и биологических средств.",
    )

    add_h(doc, "3.2. Методика фитосанитарного мониторинга с БПЛА (RGB)", 2)
    add_p(
        doc,
        "Методика применяется в период, когда повилика различима на RGB-снимках. "
        "Рабочий вход — ортофотоплан RGB (GeoTIFF), выбранный по итогам задачи 5.",
    )
    add_numbered(
        doc,
        "Планирование и облёт участка с перекрытием кадров, достаточным для сшивки.",
    )
    add_numbered(
        doc,
        "Построение RGB-ортофотоплана; имя файла удобно задавать как ДДММГГГГ_Поле_RGB.tif.",
    )
    add_numbered(
        doc,
        "Публикация съёмки в системе учёта (хозяйство, поле, дата) — слой доступен "
        "в мобильном приложении и для офисного просмотра на веб-карте.",
    )
    add_numbered(
        doc,
        "Выявление очагов: автоматический поиск по цветовым признакам повилики "
        "и/или ручное оконтуривание; удаление ложных контуров, добавление пропущенных.",
    )
    add_numbered(
        doc,
        "Учёт: число очагов, площадь каждого и суммарная площадь (га) — основа "
        "для расчёта объёма биологического рабочего раствора.",
    )
    add_fig(
        doc,
        img("e5_01_detect.png"),
        "Автоматическое выделение кандидатов очагов на RGB-ортофотоплане",
        width_cm=14.0,
    )
    add_fig(
        doc,
        img("e5_02_detect_result.png"),
        "Результат расчёта: число очагов и суммарная площадь",
        width_cm=14.0,
    )
    add_fig(
        doc,
        img("01-web-karta.png"),
        "Офисный просмотр опубликованной съёмки и очагов на веб-карте",
        width_cm=14.5,
    )

    add_h(doc, "3.3. Методика защитных мероприятий (БПЛА + биологические средства)", 2)
    add_p(
        doc,
        "Защитное мероприятие выполняется как точечное опрыскивание оконтуренных "
        "очагов биологическим средством с агродрона. Конкретный препарат выбирают "
        "из разрешённых к применению по действующему регламенту производителя "
        "(норма, кратность, сроки, совместимость). Сплошная обработка поля "
        "по настоящей методике не предусматривается — это продолжает принцип "
        "дифференцирования задачи 5.",
    )
    add_numbered(
        doc,
        "Проверить список очагов на карте (верификация / ручная правка).",
    )
    add_numbered(
        doc,
        "Ввести норму расхода рабочего раствора, л/га; при необходимости — "
        "норму препарата. Объём (л) = норма × суммарная площадь очагов (га).",
    )
    add_numbered(
        doc,
        "Сформировать полётное задание: PDF (технокарта) и KML (полигоны зон).",
    )
    add_numbered(
        doc,
        "Передать файлы пилоту; импортировать KML в пульт; приготовить раствор "
        "в рассчитанном объёме; выполнить полёт при допустимых метеоусловиях.",
    )
    add_numbered(
        doc,
        "Зафиксировать обработку; контроль эффективности — повторный облёт "
        "и/или наземный осмотр через интервал, принятый для выбранного средства.",
    )
    _, cap = add_table(
        doc,
        ["Файл", "Содержание", "Назначение"],
        [
            ["PDF", "Нормы, объёмы, карта-схема, таблица очагов", "Агроном, пилот, журнал"],
            ["KML", "Полигоны очагов с координатами", "Пульт агродрона"],
        ],
        widths=[2.5, 7.5, 5.5],
    )
    caption_table(cap, "Состав полётного задания для точечной обработки")

    add_h(doc, "3.4. Показатели учёта", 2)
    _, cap = add_table(
        doc,
        ["Показатель", "Ед.", "Роль"],
        [
            ["Число очагов", "шт.", "Интенсивность заражения"],
            ["Площадь очага / сумма", "м², га", "База для нормы раствора"],
            ["Норма раствора / препарата", "л/га", "Регламент биосредства"],
            ["Объём раствора / препарата", "л", "Заправка бака БПЛА"],
            ["Дата съёмки / обработки", "дата", "Динамика и контроль"],
        ],
        widths=[5.5, 2.5, 7.5],
    )
    caption_table(cap, "Показатели мониторинга и защиты")


def build_summary(doc):
    add_h(doc, "4. Обобщение результатов исследования", 1)
    add_p(
        doc,
        "По проекту выстроена единая производственно-исследовательская цепочка:",
    )
    add_numbered(
        doc,
        "наземная верификация данных БПЛА с разметкой классов «повилика / "
        "здоровое / сухое» и формированием эталона;",
    )
    add_numbered(
        doc,
        "сравнение типов съёмки по эталону и обоснованный выбор RGB как рабочего "
        "канала для детекции повилики;",
    )
    add_numbered(
        doc,
        "фитосанитарный мониторинг по RGB-ортофотопланам с учётом очагов "
        "и площадей;",
    )
    add_numbered(
        doc,
        "дифференцированное внесение биопрепаратов и биоагентов (фитофагов) "
        "по контурам очагов через полётное задание PDF + KML;",
    )
    add_numbered(
        doc,
        "офисный просмотр результатов на веб-карте для анализа и сводок.",
    )
    add_p(
        doc,
        "Таким образом, программный модуль верификации и методики мониторинга "
        "и защиты образуют согласованный контур: от эталона и выбора камеры "
        "до точечной биологической обработки с агродрона.",
    )

    add_h(doc, "5. Заключение", 1)
    add_p(
        doc,
        "В срок до 1 ноября 2026 года по задачам 4 и 5 достигнуты заявленные результаты:",
    )
    add_bullet(
        doc,
        "разработаны методики фитосанитарного мониторинга и защитных мероприятий "
        "против повилики полевой с использованием БПЛА и биологических средств;",
    )
    add_bullet(
        doc,
        "разработан программный модуль для наземной верификации данных БПЛА "
        "и методика дифференцированного внесения биопрепаратов и биоагентов;",
    )
    add_bullet(
        doc,
        "результаты исследования обобщены в настоящем заключительном отчёте.",
    )
    add_p(
        doc,
        "Практический минимум применения: RGB-съёмка и ортофотоплан → верификация "
        "и оконтуривание очагов → полётное задание PDF + KML → точечное внесение "
        "биологического средства с агродрона → контроль эффекта.",
    )
    add_p(doc, "", indent=False, space_after=12)
    add_p(
        doc,
        "Конец отчёта",
        italic=True,
        size=10,
        center=True,
        indent=False,
        color=MUTED,
    )


def build() -> Path:
    global FIG, TBL
    FIG = 0
    TBL = 0

    doc = Document()
    configure(doc)
    setup_sections(doc)
    build_title(doc)
    build_toc(doc)
    build_intro(doc)
    build_task5(doc)
    build_task4(doc)
    build_summary(doc)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    try:
        DESKTOP.parent.mkdir(parents=True, exist_ok=True)
        doc.save(DESKTOP)
    except Exception as e:
        print("desktop skip:", e)
    print("wrote", OUT, "figures", FIG, "tables", TBL)
    return OUT


if __name__ == "__main__":
    build()
