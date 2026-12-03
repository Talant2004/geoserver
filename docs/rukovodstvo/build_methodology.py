#!/usr/bin/env python3
"""Методики фитосанитарного мониторинга и защитных мероприятий
против повилики полевой с использованием БПЛА и биологических средств.
Задача 4 (январь — 1 ноября 2026).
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
OUT = ROOT / "Методики_мониторинг_и_защита_повилика_БПЛА.docx"
DESKTOP = Path.home() / "Desktop" / "Методики_мониторинг_и_защита_повилика_БПЛА.docx"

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
        r = hp.add_run("Методики мониторинга и защиты · повилика полевая · БПЛА")
        set_run_font(r, size=8, italic=True, color=MUTED)
        add_bottom_border(hp, color="C5D0C8", sz="6")
        hp.paragraph_format.first_line_indent = Cm(0)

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


def add_p(doc, text, *, bold=False, italic=False, size=12, center=False, indent=True, space_after=0, color=None):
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
    # clear default and set text with font
    if p.runs:
        p.runs[0].text = text
        set_run_font(p.runs[0], size=12)
    else:
        r = p.add_run(text)
        set_run_font(r, size=12)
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
        r = p.add_run(text)
        set_run_font(r, size=12)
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
            r = p.add_run(val)
            set_run_font(r, size=10)
            if i % 2:
                shade_cell(cell, TABLE_ALT)
            set_cell_borders(cell)
    if widths:
        for row in table.rows:
            for j, w in enumerate(widths):
                row.cells[j].width = Cm(w)
    # caption
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.first_line_indent = Cm(0)
    cap.paragraph_format.space_before = Pt(4)
    cap.paragraph_format.space_after = Pt(10)
    r0 = cap.add_run(f"Таблица {TBL}. ")
    set_run_font(r0, size=10, bold=True, color=ACCENT)
    return table, cap


def caption_table(cap_paragraph, text: str):
    r = cap_paragraph.add_run(text)
    set_run_font(r, size=10, italic=True, color=MUTED)


def add_callout(doc, title, body):
    table = doc.add_table(rows=1, cols=1)
    cell = table.cell(0, 0)
    shade_cell(cell, CALLOUT)
    set_cell_borders(cell, color="A8C4B8", sz="6")
    p0 = cell.paragraphs[0]
    p0.clear()
    p0.paragraph_format.first_line_indent = Cm(0)
    r = p0.add_run(title)
    set_run_font(r, size=11, bold=True, color=ACCENT)
    p1 = cell.add_paragraph()
    p1.paragraph_format.first_line_indent = Cm(0)
    r2 = p1.add_run(body)
    set_run_font(r2, size=11)
    spacer = doc.add_paragraph()
    spacer.paragraph_format.first_line_indent = Cm(0)
    spacer.paragraph_format.space_after = Pt(6)


def build_title(doc):
    for _ in range(2):
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0)

    add_p(doc, "ЗАДАЧА 4", bold=True, size=12, center=True, indent=False, color=MUTED)
    line = add_p(doc, "", indent=False)
    add_bottom_border(line, sz="18")

    add_p(
        doc,
        "МЕТОДИКИ ПРОВЕДЕНИЯ ФИТОСАНИТАРНОГО МОНИТОРИНГА",
        bold=True,
        size=16,
        center=True,
        indent=False,
        color=ACCENT,
    )
    add_p(
        doc,
        "И ЗАЩИТНЫХ МЕРОПРИЯТИЙ ПРОТИВ ПОВИЛИКИ ПОЛЕВОЙ",
        bold=True,
        size=16,
        center=True,
        indent=False,
        color=ACCENT,
    )
    add_p(
        doc,
        "с использованием беспилотного летательного аппарата",
        bold=True,
        size=13,
        center=True,
        indent=False,
    )
    add_p(
        doc,
        "и биологических средств",
        bold=True,
        size=13,
        center=True,
        indent=False,
    )

    add_p(doc, "", indent=False, space_after=12)

    meta = doc.add_table(rows=5, cols=2)
    meta.alignment = WD_TABLE_ALIGNMENT.CENTER
    pairs = [
        ("Объект", "Повилика полевая (Cuscuta campestris Yunck.)"),
        ("Срок выполнения", "январь 2026 г. — до 1 ноября 2026 г."),
        ("Ожидаемый результат", "Разработанные методики мониторинга и защиты"),
        ("Средства", "БПЛА (аэрофотосъёмка и опрыскивание), биологические препараты"),
        ("Версия документа", "1.0 · октябрь 2026 г."),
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
        r0 = p0.add_run(k)
        set_run_font(r0, size=10, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))
        p1 = c1.paragraphs[0]
        p1.paragraph_format.first_line_indent = Cm(0)
        r1 = p1.add_run(v)
        set_run_font(r1, size=10)
        c0.width = Cm(4.5)
        c1.width = Cm(11.0)

    add_p(doc, "", indent=False, space_after=18)
    add_p(
        doc,
        "Документ содержит описание разработанных методик и порядок их применения "
        "в производственно-экспериментальных условиях.",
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
        "1. Общие положения",
        "2. Цель и задачи методик",
        "3. Термины и обозначения",
        "4. Методика фитосанитарного мониторинга с использованием БПЛА",
        "    4.1. Область применения",
        "    4.2. Средства и исходные данные",
        "    4.3. Порядок проведения мониторинга",
        "    4.4. Выявление и учёт очагов",
        "    4.5. Критерии и показатели",
        "5. Методика защитных мероприятий с использованием БПЛА и биологических средств",
        "    5.1. Область применения",
        "    5.2. Принцип точечной обработки",
        "    5.3. Подготовка полётного задания",
        "    5.4. Приготовление рабочего раствора биологического средства",
        "    5.5. Проведение опрыскивания",
        "    5.6. Контроль эффективности",
        "6. Техника безопасности и ограничения",
        "7. Ожидаемый результат и оформление",
        "Приложение А. Формы учёта",
    ]
    for it in items:
        add_p(doc, it, indent=False, size=12, space_after=2)
    doc.add_page_break()


def build_body(doc):
    # 1
    add_h(doc, "1. Общие положения", 1)
    add_p(
        doc,
        "Настоящие методики разработаны в рамках задачи 4 на период с января 2026 года "
        "по 1 ноября 2026 года и регламентируют проведение фитосанитарного мониторинга "
        "и защитных мероприятий против повилики полевой (Cuscuta campestris Yunck.) "
        "с применением беспилотных летательных аппаратов (БПЛА) и биологических средств защиты растений.",
    )
    add_p(
        doc,
        "Методики предназначены для специалистов служб защиты растений, агрономов хозяйств "
        "и операторов агродронов. Они описывают полный цикл: дистанционное выявление очагов "
        "по ортофотоплану → оконтуривание → расчёт нормы и объёма биологического рабочего "
        "раствора → формирование полётного задания (PDF и KML) → точечное опрыскивание → "
        "оценка эффективности.",
    )
    add_p(
        doc,
        "Повилика полевая — облигатный паразит, формирующий локальные очаги в посевах "
        "и на залежах. Сплошная химическая или механическая обработка поля часто избыточна; "
        "точечное внесение биологического препарата по контурам очагов с БПЛА снижает "
        "расход средства и нагрузку на агроценоз при сохранении целевого воздействия на паразита.",
    )

    # 2
    add_h(doc, "2. Цель и задачи методик", 1)
    add_p(
        doc,
        "Цель — обеспечить воспроизводимый порядок фитосанитарного мониторинга повилики "
        "полевой и проведения защитных мероприятий с использованием БПЛА и биологических средств.",
    )
    add_p(doc, "Задачи:", indent=False)
    add_numbered(doc, "определить этапы и параметры аэрофотосъёмки и подготовки ортофотоплана;")
    add_numbered(doc, "установить порядок выявления, оконтуривания и учёта очагов повилики;")
    add_numbered(doc, "регламентировать подготовку полётного задания для точечного опрыскивания;")
    add_numbered(doc, "описать применение биологических средств через БПЛА по зонам очагов;")
    add_numbered(doc, "задать показатели контроля эффективности защитных мероприятий.")

    add_callout(
        doc,
        "Ожидаемый результат задачи 4",
        "Разработаны методики проведения фитосанитарного мониторинга и защитных мероприятий "
        "против повилики полевой с использованием беспилотного летательного аппарата "
        "и биологических средств (срок исполнения — до 1 ноября 2026 г.).",
    )

    # 3
    add_h(doc, "3. Термины и обозначения", 1)
    _, cap = add_table(
        doc,
        ["Термин", "Определение"],
        [
            ["Очаг повилики", "Локальный участок с визуально/программно выделяемым поражением повиликой"],
            ["Ортофотоплан", "Геопривязанный растр (GeoTIFF), результат сшивки кадров БПЛА"],
            ["Точечная обработка", "Опрыскивание только по контурам очагов, без сплошного покрытия поля"],
            ["Полётное задание", "PDF (технокарта) и KML (полигоны зон) для пульта агродрона"],
            ["Биологическое средство", "Препарат биологического происхождения, разрешённый для применения"],
            ["Норма расхода", "Объём рабочего раствора или препарата на 1 га площади очагов, л/га"],
            ["GSD", "Размер пикселя на местности (см/пикс), характеристика детальности съёмки"],
        ],
        widths=[4.5, 11.0],
    )
    caption_table(cap, "Основные термины")

    # 4
    add_h(doc, "4. Методика фитосанитарного мониторинга с использованием БПЛА", 1)

    add_h(doc, "4.1. Область применения", 2)
    add_p(
        doc,
        "Методика применяется для регулярного и внепланового обследования полей, "
        "залежей и прилегающих участков на наличие повилики полевой в период вегетации, "
        "когда паразит различим на RGB-снимках (как правило, с фазы активного роста "
        "до увядания культуры-хозяина).",
    )

    add_h(doc, "4.2. Средства и исходные данные", 2)
    add_p(doc, "Для мониторинга используют:", indent=False)
    add_bullet(doc, "БПЛА мультироторного или самолётного типа с RGB-камерой;")
    add_bullet(doc, "программу фотограмметрической обработки (построение ортофотоплана);")
    add_bullet(doc, "программно-аппаратный комплекс учёта съёмок и очагов (сервер геоданных, веб-карта, мобильное приложение);")
    add_bullet(doc, "при необходимости — наземную верификацию сомнительных контуров.")
    add_p(
        doc,
        "На вход модуля учёта поступает готовый GeoTIFF (рекомендуется Cloud-Optimized GeoTIFF). "
        "Сырые кадры в систему мониторинга не загружают.",
    )

    add_h(doc, "4.3. Порядок проведения мониторинга", 2)
    add_numbered(
        doc,
        "Планирование облёта. Определяют границы участка, высоту полёта и перекрытие кадров "
        "так, чтобы GSD обеспечивал уверенное различение пятен повилики (ориентир — "
        "не грубее 3–5 см/пикс для полевых условий; точное значение фиксируют в журнале).",
    )
    add_numbered(
        doc,
        "Аэрофотосъёмка. Выполняют плановый полёт в устойчивых условиях освещения "
        "(предпочтительно ясная или рассеянная облачность, без сильного ветра и дымки).",
    )
    add_numbered(
        doc,
        "Построение ортофотоплана. Кадры сшивают; результат сохраняют как GeoTIFF. "
        "Рекомендуемое имя файла: ДДММГГГГ_Поле_RGB.tif.",
    )
    add_numbered(
        doc,
        "Публикация съёмки. Ортофотоплан загружают на сервер геоданных с указанием "
        "хозяйства, поля и даты съёмки. После публикации слой доступен в веб-карте "
        "и в мобильном приложении.",
    )
    add_numbered(
        doc,
        "Выявление очагов. Выполняют автоматический поиск по цветовым признакам "
        "и/или ручное оконтуривание на карте. Автоматические кандидаты проверяют; "
        "лишние удаляют, пропущенные добавляют.",
    )
    add_numbered(
        doc,
        "Фиксация результатов. Для каждого очага сохраняют геометрию, площадь, "
        "дату и источник (авто / вручную). Каталог съёмок и слой очагов образуют "
        "базу мониторинга сезона.",
    )

    _, cap = add_table(
        doc,
        ["Этап", "Исполнитель", "Результат"],
        [
            ["Облёт", "Оператор БПЛА", "Набор кадров с GPS"],
            ["Сшивка", "Специалист обработки", "GeoTIFF ортофотоплана"],
            ["Публикация", "Оператор ПК", "Слой на сервере геоданных"],
            ["Оконтуривание", "Агроном / оператор", "Полигоны очагов, площадь"],
            ["Учёт", "Система / агроном", "Каталог съёмок и очагов"],
        ],
        widths=[3.5, 5.0, 7.0],
    )
    caption_table(cap, "Роли на этапах мониторинга")

    add_h(doc, "4.4. Выявление и учёт очагов", 2)
    add_p(
        doc,
        "Автоматическое выделение опирается на спектрально-цветовые признаки повилики "
        "на RGB-ортофотоплане (жёлто-оранжевые / характерные тона паразита на фоне культуры). "
        "Чувствительность алгоритма подбирают по превью маски так, чтобы минимизировать "
        "ложные срабатывания на сухой траве и почве. Затем строят контуры очагов "
        "(с буфером при необходимости) и передают их в слой учёта.",
    )
    add_p(
        doc,
        "Ручное оконтуривание выполняют в мобильном приложении: последовательные точки "
        "контура на карте, сохранение полигона с автоматическим расчётом площади. "
        "Итоговый набор очагов — основа и для мониторинга, и для последующей защиты.",
    )

    add_h(doc, "4.5. Критерии и показатели", 2)
    _, cap = add_table(
        doc,
        ["Показатель", "Единица", "Назначение"],
        [
            ["Число очагов на поле", "шт.", "Интенсивность заражения"],
            ["Площадь очага", "м² / га", "Масштаб поражения"],
            ["Суммарная площадь очагов", "га", "База для нормы раствора"],
            ["Доля площади поля", "%", "Сравнение полей и сезонов"],
            ["Дата съёмки / фиксации", "дата", "Динамика во времени"],
        ],
        widths=[5.0, 3.0, 7.5],
    )
    caption_table(cap, "Показатели мониторинга")

    add_p(
        doc,
        "Повторные облёты в сезоне позволяют оценить динамику очагов и эффективность "
        "ранее проведённых защитных мероприятий (см. раздел 5.6).",
    )

    # 5
    add_h(doc, "5. Методика защитных мероприятий с использованием БПЛА и биологических средств", 1)

    add_h(doc, "5.1. Область применения", 2)
    add_p(
        doc,
        "Методика применяется после выявления и оконтуривания очагов повилики полевой "
        "для точечного внесения биологического средства с агродрона. "
        "Выбор конкретного препарата — из числа биологических средств, разрешённых "
        "к применению на культуре и объекте в соответствии с действующим реестром "
        "и регламентом производителя (норма, кратность, сроки ожидания, совместимость).",
    )

    add_h(doc, "5.2. Принцип точечной обработки", 2)
    add_p(
        doc,
        "Обработке подлежат только оконтуренные очаги (и при необходимости заданный "
        "технологический буфер вокруг контура). Сплошное опрыскивание всего поля "
        "по настоящей методике не предусмотрено. Такой подход сокращает расход "
        "биологического препарата и ограничивает воздействие на непоражённые участки.",
    )

    add_h(doc, "5.3. Подготовка полётного задания", 2)
    add_p(doc, "В мобильном приложении учёта очагов выполняют:", indent=False)
    add_numbered(doc, "проверку списка очагов (удаление ложных, добавление пропущенных);")
    add_numbered(
        doc,
        "ввод нормы расхода рабочего раствора биологического средства, л/га "
        "(по регламенту препарата и технологии опрыскивания БПЛА);",
    )
    add_numbered(
        doc,
        "при необходимости — ввод нормы расхода препарата, л/га;",
    )
    add_numbered(
        doc,
        "автоматический расчёт: объём раствора (л) = норма (л/га) × суммарная площадь очагов (га); "
        "аналогично — объём препарата, если норма задана;",
    )
    add_numbered(
        doc,
        "формирование полётного задания: PDF (технологическая карта) и KML "
        "(полигоны зон обработки для пульта агродрона);",
    )
    add_numbered(doc, "передачу файлов оператору БПЛА.")

    _, cap = add_table(
        doc,
        ["Файл", "Содержание", "Кто использует"],
        [
            ["PDF", "Хозяйство, поле, нормы, объёмы, карта-схема, таблица очагов", "Агроном, пилот, журнал работ"],
            ["KML", "Полигоны очагов с координатами контуров", "Пульт агродрона"],
        ],
        widths=[2.5, 8.5, 4.5],
    )
    caption_table(cap, "Состав полётного задания")

    add_h(doc, "5.4. Приготовление рабочего раствора биологического средства", 2)
    add_p(
        doc,
        "Рабочий раствор готовят непосредственно перед вылетом в объёме, рассчитанном "
        "по полётному заданию, с соблюдением инструкции к биологическому препарату:",
    )
    add_bullet(doc, "температура и качество воды — по регламенту производителя;")
    add_bullet(doc, "порядок растворения / суспендирования — без нарушения жизнеспособности агента (для живых препаратов);")
    add_bullet(doc, "срок использования готового раствора — не превышать указанный в инструкции;")
    add_bullet(doc, "средства индивидуальной защиты — по паспорту безопасности препарата.")
    add_p(
        doc,
        "Норма расхода рабочего раствора для БПЛА задаётся с учётом типа распылителей, "
        "скорости и высоты полёта так, чтобы обеспечить покрытие поверхности очага "
        "без недопустимого сноса. Конкретные л/га для выбранного биосредства "
        "фиксируют в журнале обработки и в карточке полётного задания.",
    )

    add_h(doc, "5.5. Проведение опрыскивания", 2)
    add_numbered(doc, "Импортировать KML в программное обеспечение пульта агродрона.")
    add_numbered(doc, "Сверить по PDF хозяйство, поле, число очагов, площадь и объём раствора.")
    add_numbered(doc, "Заправить бак приготовленным рабочим раствором биологического средства.")
    add_numbered(
        doc,
        "Выполнить полёт с точечным опрыскиванием по полигонам KML при допустимых "
        "метеоусловиях (ветер, температура, отсутствие осадков — по регламенту препарата и БПЛА).",
    )
    add_numbered(
        doc,
        "Зафиксировать факт обработки: дата, время, оператор, препарат, фактический "
        "расход, отклонения от задания (если были).",
    )

    add_callout(
        doc,
        "Ключевое требование",
        "Без файла KML пульт не получает геопривязанные зоны обработки из системы мониторинга. "
        "Одного PDF недостаточно: контуры для облёта очагов передаёт именно KML.",
    )

    add_h(doc, "5.6. Контроль эффективности", 2)
    add_p(
        doc,
        "Эффективность защитного мероприятия оценивают через заданный интервал "
        "(по биологическим особенностям повилики и регламенту препарата), сочетая:",
    )
    add_bullet(doc, "повторную аэрофотосъёмку и сравнение суммарной площади / числа очагов;")
    add_bullet(doc, "наземный осмотр контрольных очагов (угнетение, отмирание паразита, состояние хозяина);")
    add_bullet(doc, "при необходимости — повторную точечную обработку по обновлённым контурам.")
    add_p(
        doc,
        "Результаты заносят в форму учёта (приложение А). Снижение площади активных очагов "
        "и отсутствие разрастания на контрольных точках считают положительным исходом "
        "при соблюдении регламента биосредства.",
    )

    # 6
    add_h(doc, "6. Техника безопасности и ограничения", 1)
    add_bullet(doc, "Соблюдать правила полётов БПЛА и требования воздушного законодательства.")
    add_bullet(doc, "Не проводить опрыскивание при ветре и осадках выше допустимых для препарата и аппарата.")
    add_bullet(doc, "Не применять биологические средства вне зарегистрированных культур, норм и сроков.")
    add_bullet(doc, "Хранить и утилизировать остатки раствора по инструкции производителя.")
    add_bullet(doc, "Разграничивать роли: агроном отвечает за выбор препарата и нормы; пилот — за безопасный полёт и точность следования KML.")

    # 7
    add_h(doc, "7. Ожидаемый результат и оформление", 1)
    add_p(
        doc,
        "По итогам выполнения задачи 4 (срок окончания — до 1 ноября 2026 года) "
        "считаются разработанными и готовыми к применению:",
    )
    add_numbered(
        doc,
        "методика фитосанитарного мониторинга повилики полевой с использованием БПЛА "
        "(съёмка → ортофотоплан → выявление и учёт очагов);",
    )
    add_numbered(
        doc,
        "методика защитных мероприятий с использованием БПЛА и биологических средств "
        "(полётное задание PDF+KML → точечное опрыскивание → контроль эффективности).",
    )
    add_p(
        doc,
        "Настоящий документ является формой представления указанного результата. "
        "Практическое применение сопровождается журналами съёмок и обработок "
        "по формам приложения А.",
    )

    doc.add_page_break()
    add_h(doc, "Приложение А. Формы учёта", 1)

    add_h(doc, "А.1. Журнал фитосанитарного мониторинга (фрагмент)", 2)
    _, cap = add_table(
        doc,
        ["Дата", "Хозяйство / поле", "GSD", "Очагов, шт.", "Σ площадь, га", "Исполнитель"],
        [
            ["", "", "", "", "", ""],
            ["", "", "", "", "", ""],
            ["", "", "", "", "", ""],
            ["", "", "", "", "", ""],
        ],
        widths=[2.2, 4.0, 2.0, 2.3, 2.5, 2.5],
    )
    caption_table(cap, "Форма журнала мониторинга")

    add_h(doc, "А.2. Журнал защитной обработки БПЛА (фрагмент)", 2)
    _, cap = add_table(
        doc,
        ["Дата", "Препарат (био)", "Норма, л/га", "Объём, л", "Очагов", "Пилот / агроном"],
        [
            ["", "", "", "", "", ""],
            ["", "", "", "", "", ""],
            ["", "", "", "", "", ""],
            ["", "", "", "", "", ""],
        ],
        widths=[2.2, 3.5, 2.5, 2.2, 2.0, 3.1],
    )
    caption_table(cap, "Форма журнала обработки")

    add_p(doc, "", indent=False, space_after=18)
    add_p(
        doc,
        "Конец документа",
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
    build_body(doc)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    try:
        DESKTOP.parent.mkdir(parents=True, exist_ok=True)
        doc.save(DESKTOP)
    except Exception as e:
        print("desktop skip:", e)
    print("wrote", OUT, "tables", TBL)
    return OUT


if __name__ == "__main__":
    build()
