# -*- coding: utf-8 -*-
"""
Генератор отчёта по проектному экзамену «Seifullin Campus» (ГОСТ 7.32 / КазАТИУ)
Создаёт файл: /report/Проектный_экзамен_Seifullin_Campus_2026.docx
Включает все исправления оформления, согласованные таблицы (1–10 + Приложение А),
реальные иллюстрации 300 DPI (Рисунки 1–6) и автообновляемое оглавление.
"""

from pathlib import Path
from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor


ROOT_DIR = Path(__file__).resolve().parent.parent
DIAG_OUT = ROOT_DIR / "diagrams" / "output"
REPORT_DIR = Path(__file__).resolve().parent
OUT_DOCX = REPORT_DIR / "Проектный_экзамен_Seifullin_Campus_2026.docx"


def set_run_font(run, name="Times New Roman", size_pt=14, bold=False, italic=False, color=None):
    run.font.name = name
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), name)
    rFonts.set(qn("w:hAnsi"), name)
    rFonts.set(qn("w:cs"), name)
    rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = color


def add_page_number_field(paragraph):
    run = paragraph.add_run()
    set_run_font(run, size_pt=12)
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls("w"))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


def enable_update_fields_on_open(doc: Document):
    settings = doc.settings.element
    if settings.find(qn("w:updateFields")) is None:
        el = OxmlElement("w:updateFields")
        el.set(qn("w:val"), "true")
        settings.append(el)


def configure_styles(doc: Document):
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(14)
    normal.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
    rPr = normal.element.get_or_add_rPr()
    rFonts = OxmlElement("w:rFonts")
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rFonts.set(qn(attr), "Times New Roman")
    rPr.insert(0, rFonts)

    for lvl in (1, 2):
        st = doc.styles[f"Heading {lvl}"]
        st.font.name = "Times New Roman"
        st.font.size = Pt(14)
        st.font.bold = True
        st.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
        hrPr = st.element.get_or_add_rPr()
        hrFonts = hrPr.find(qn("w:rFonts"))
        if hrFonts is None:
            hrFonts = OxmlElement("w:rFonts")
            hrPr.insert(0, hrFonts)
        for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            hrFonts.set(qn(attr), "Times New Roman")


def add_body_p(doc: Document, text: str, bold_prefix: str = "", space_after_pt=0, indent=True):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(0)
    pf.space_after = Pt(space_after_pt)
    pf.first_line_indent = Cm(1.25 if indent else 0.0)
    if bold_prefix:
        r_b = p.add_run(bold_prefix)
        set_run_font(r_b, size_pt=14, bold=True)
    if text:
        r = p.add_run(text)
        set_run_font(r, size_pt=14)
    return p


def add_bullet_p(doc: Document, lead: str, text: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.first_line_indent = Cm(1.25)
    r_dash = p.add_run("— ")
    set_run_font(r_dash, size_pt=14)
    if lead:
        r_lead = p.add_run(lead)
        set_run_font(r_lead, size_pt=14, bold=True)
    r_txt = p.add_run(text)
    set_run_font(r_txt, size_pt=14)
    return p


def add_h1(doc: Document, title: str, page_break=True, is_toc_heading=True):
    if page_break:
        doc.add_page_break()
    if is_toc_heading:
        p = doc.add_heading(level=1)
    else:
        p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.line_spacing = 1.35
    pf.space_before = Pt(0)
    pf.space_after = Pt(12)
    pf.first_line_indent = Cm(0)
    pf.keep_with_next = True
    p.clear()
    r = p.add_run(title)
    set_run_font(r, size_pt=14, bold=True)
    return p


def add_h2(doc: Document, title: str):
    p = doc.add_heading(level=2)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.line_spacing = 1.35
    pf.space_before = Pt(12)
    pf.space_after = Pt(6)
    pf.first_line_indent = Cm(1.25)
    pf.keep_with_next = True
    p.clear()
    r = p.add_run(title)
    set_run_font(r, size_pt=14, bold=True)
    return p


def set_cell_margins(cell, top=65, bottom=65, left=100, right=100):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m_name, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{m_name}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_cell_shading(cell, fill_hex: str):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_row_cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))


def set_row_header(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))


def set_table_borders(table, color="000000", sz="4"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f"</w:tblBorders>"
    )
    tblPr.append(borders)


def add_styled_table(
    doc: Document,
    caption: str,
    headers: list[str],
    rows: list[list[str]],
    col_widths_cm: list[float],
    font_size_pt: float = 11.5,
    center_cols: set[int] | None = None,
    bold_last_row: bool = False,
):
    center_cols = center_cols or set()

    # Подпись таблицы (по ГОСТ 7.32: слева без абзацного отступа, keep_with_next)
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p_cap.paragraph_format
    pf.space_before = Pt(8)
    pf.space_after = Pt(4)
    pf.line_spacing = 1.15
    pf.first_line_indent = Cm(0)
    pf.keep_with_next = True
    rc = p_cap.add_run(caption)
    set_run_font(rc, size_pt=13, bold=False)

    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table, color="334155", sz="4")

    # Заголовок
    hdr_row = table.rows[0]
    set_row_cant_split(hdr_row)
    set_row_header(hdr_row)
    for c_idx, h_text in enumerate(headers):
        cell = hdr_row.cells[c_idx]
        cell.width = Cm(col_widths_cm[c_idx])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_margins(cell, top=75, bottom=75, left=85, right=85)
        set_cell_shading(cell, "E2E8F0")
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.1
        p.paragraph_format.first_line_indent = Cm(0)
        r = p.add_run(h_text)
        set_run_font(r, size_pt=font_size_pt, bold=True)

    # Строки данных
    for r_idx, row_vals in enumerate(rows):
        row = table.rows[r_idx + 1]
        set_row_cant_split(row)
        is_last = bold_last_row and (r_idx == len(rows) - 1)
        for c_idx, val in enumerate(row_vals):
            cell = row.cells[c_idx]
            cell.width = Cm(col_widths_cm[c_idx])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell, top=60, bottom=60, left=85, right=85)
            if is_last:
                set_cell_shading(cell, "F1F5F9")
            p = cell.paragraphs[0]
            p.alignment = (
                WD_ALIGN_PARAGRAPH.CENTER
                if c_idx in center_cols
                else WD_ALIGN_PARAGRAPH.LEFT
            )
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.12
            p.paragraph_format.first_line_indent = Cm(0)
            r = p.add_run(val)
            set_run_font(r, size_pt=font_size_pt, bold=is_last)

    # Пустой абзац после таблицы для аккуратного отступа
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(6)
    sp.paragraph_format.line_spacing = 1.0
    sp.paragraph_format.first_line_indent = Cm(0)
    return table


def add_figure(doc: Document, img_path: Path, caption: str, width_cm: float = 16.2):
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p_img.paragraph_format
    pf.space_before = Pt(10)
    pf.space_after = Pt(4)
    pf.first_line_indent = Cm(0)
    pf.keep_with_next = True
    run = p_img.add_run()
    run.add_picture(str(img_path), width=Cm(width_cm))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf_c = p_cap.paragraph_format
    pf_c.space_before = Pt(0)
    pf_c.space_after = Pt(10)
    pf_c.line_spacing = 1.15
    pf_c.first_line_indent = Cm(0)
    r_c = p_cap.add_run(caption)
    set_run_font(r_c, size_pt=13, bold=False)


def build_title_page(doc: Document):
    # Верхний блок министерства и университета
    lines_top = [
        ("МИНИСТЕРСТВО СЕЛЬСКОГО ХОЗЯЙСТВА РЕСПУБЛИКИ КАЗАХСТАН", 13, True),
        ("НАО «КАЗАХСКИЙ АГРОТЕХНИЧЕСКИЙ ИССЛЕДОВАТЕЛЬСКИЙ УНИВЕРСИТЕТ ИМЕНИ С. СЕЙФУЛЛИНА»", 13, True),
    ]
    for txt, sz, bld in lines_top:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.25
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.first_line_indent = Cm(0)
        r = p.add_run(txt)
        set_run_font(r, size_pt=sz, bold=bld)

    # Вертикальный отступ до блока названия работы
    p_sp1 = doc.add_paragraph()
    p_sp1.paragraph_format.space_before = Pt(64)
    p_sp1.paragraph_format.space_after = Pt(0)

    p_ex = doc.add_paragraph()
    p_ex.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_ex.paragraph_format.space_before = Pt(0)
    p_ex.paragraph_format.space_after = Pt(6)
    p_ex.paragraph_format.first_line_indent = Cm(0)
    r = p_ex.add_run("ПРОЕКТНЫЙ ЭКЗАМЕН")
    set_run_font(r, size_pt=16, bold=True)

    p_disc = doc.add_paragraph()
    p_disc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_disc.paragraph_format.space_before = Pt(0)
    p_disc.paragraph_format.space_after = Pt(16)
    p_disc.paragraph_format.first_line_indent = Cm(0)
    r = p_disc.add_run("по дисциплине «Управление IT-проектами»")
    set_run_font(r, size_pt=14, bold=False)

    p_theme = doc.add_paragraph()
    p_theme.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_theme.paragraph_format.line_spacing = 1.35
    p_theme.paragraph_format.space_before = Pt(0)
    p_theme.paragraph_format.space_after = Pt(64)
    p_theme.paragraph_format.first_line_indent = Cm(0)
    r = p_theme.add_run("Тема: «Создание мобильного приложения цифрового кампуса «Seifullin Campus»»")
    set_run_font(r, size_pt=15, bold=True)

    # Правый блок сведений об авторе и руководителе (невидимая таблица 2 колонки: отступ 7.2 см + блок 9.3 см)
    tbl = doc.add_table(rows=1, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    # Убираем все границы
    tblPr = tbl._tbl.tblPr
    tblPr.append(
        parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            f'<w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
            f'<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
            f"</w:tblBorders>"
        )
    )
    c_left = tbl.rows[0].cells[0]
    c_right = tbl.rows[0].cells[1]
    c_left.width = Cm(6.8)
    c_right.width = Cm(9.7)

    info_lines = [
        ("Выполнил студент: ", "Кузембаев Данияр Русланович"),
        ("Шифр группы: ", "05-057-23-14"),
        ("Образовательная программа: ", "Бизнес-информатика"),
        ("Проектный экзамен защищён, оценка ", "_______________"),
        ("Руководитель: ", "ст. преподаватель Шынтемір И.Б."),
    ]
    c_right.paragraphs[0].clear()
    for idx, (k, v) in enumerate(info_lines):
        p = c_right.paragraphs[0] if idx == 0 else c_right.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.line_spacing = 1.25
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.first_line_indent = Cm(0)
        rk = p.add_run(k)
        set_run_font(rk, size_pt=13, bold=False)
        rv = p.add_run(v)
        set_run_font(rv, size_pt=13, bold=(idx == 0))

    # Город и год внизу титульного листа
    p_sp2 = doc.add_paragraph()
    p_sp2.paragraph_format.space_before = Pt(92)
    p_sp2.paragraph_format.space_after = Pt(0)

    p_city = doc.add_paragraph()
    p_city.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_city.paragraph_format.space_before = Pt(0)
    p_city.paragraph_format.space_after = Pt(0)
    p_city.paragraph_format.first_line_indent = Cm(0)
    rc = p_city.add_run("Астана 2026")
    set_run_font(rc, size_pt=14, bold=False)


def build_toc_page(doc: Document):
    add_h1(doc, "СОДЕРЖАНИЕ", page_break=True, is_toc_heading=False)

    # Поле автособираемого оглавления Word с предзаполненным аккуратным содержимым
    p_toc = doc.add_paragraph()
    p_toc.paragraph_format.space_before = Pt(0)
    p_toc.paragraph_format.space_after = Pt(0)
    p_toc.paragraph_format.first_line_indent = Cm(0)

    r_begin = p_toc.add_run()
    r_begin._r.append(parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w")))
    r_instr = p_toc.add_run()
    r_instr._r.append(
        parse_xml(r'<w:instrText %s xml:space="preserve"> TOC \o "1-2" \h \z \u </w:instrText>' % nsdecls("w"))
    )
    r_sep = p_toc.add_run()
    r_sep._r.append(parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w")))

    # Видимые строки оглавления с правым табулятором (обновляются автоматически в Word при открытии / F9)
    toc_entries = [
        ("ВВЕДЕНИЕ", "3", False),
        ("1 БИЗНЕС-ОБОСНОВАНИЕ, УСТАВ ПРОЕКТА И ЗАИНТЕРЕСОВАННЫЕ СТОРОНЫ", "4", True),
        ("    1.1 Бизнес-обоснование и устав проекта", "4", False),
        ("    1.2 Анализ заинтересованных сторон и матрица ответственности", "6", False),
        ("2 ТРЕБОВАНИЯ К ПРОДУКТУ, PRODUCT BACKLOG И WBS", "8", True),
        ("    2.1 Описание пользователей и требований к продукту", "8", False),
        ("    2.2 Product Backlog и приоритизация функций", "9", False),
        ("    2.3 Иерархическая структура работ (WBS)", "11", False),
        ("3 КАЛЕНДАРНОЕ ПЛАНИРОВАНИЕ, РЕСУРСЫ И БЮДЖЕТ ПРОЕКТА", "14", True),
        ("    3.1 Дорожная карта, календарный план и план релизов", "14", False),
        ("    3.2 Организация команды, методология и оценка бюджета", "16", False),
        ("4 УПРАВЛЕНИЕ РИСКАМИ, КАЧЕСТВОМ, КОММУНИКАЦИЯМИ И POWER BI", "19", True),
        ("    4.1 План коммуникаций и управление качеством", "19", False),
        ("    4.2 Реестр и матрица рисков", "20", False),
        ("    4.3 Аналитический дашборд мониторинга проекта в Power BI", "23", False),
        ("ЗАКЛЮЧЕНИЕ", "26", False),
        ("СПИСОК ИСПОЛЬЗОВАННОЙ ЛИТЕРАТУРЫ", "27", False),
        ("ПРИЛОЖЕНИЕ А. Программно-аналитические артефакты проекта", "28", False),
    ]

    for idx, (label, pg, is_section) in enumerate(toc_entries):
        p_line = p_toc if idx == 0 else doc.add_paragraph()
        p_line.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pf = p_line.paragraph_format
        pf.line_spacing = 1.18
        pf.space_before = Pt(3 if is_section else 0)
        pf.space_after = Pt(2)
        pf.first_line_indent = Cm(0)
        pf.tab_stops.add_tab_stop(Cm(16.4), WD_ALIGN_PARAGRAPH.RIGHT, 2)  # 2 = dots leader

        r_lbl = p_line.add_run(f"{label}\t{pg}")
        set_run_font(r_lbl, size_pt=12.5, bold=is_section)

    p_end = doc.add_paragraph()
    p_end.paragraph_format.space_before = Pt(0)
    p_end.paragraph_format.space_after = Pt(0)
    r_end = p_end.add_run()
    r_end._r.append(parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w")))


def main() -> None:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    doc = Document()

    # Поля по ГОСТ 7.32: верх 20 мм, низ 20 мм, левое 30 мм, правое 15 мм
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.0)
    sec.bottom_margin = Cm(2.0)
    sec.left_margin = Cm(3.0)
    sec.right_margin = Cm(1.5)
    sec.different_first_page_header_footer = True

    footer_p = sec.footer.paragraphs[0]
    footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_page_number_field(footer_p)

    configure_styles(doc)
    enable_update_fields_on_open(doc)

    # 1. Титульный лист
    build_title_page(doc)

    # 2. Содержание (на 1 странице)
    build_toc_page(doc)

    # 3. Введение
    add_h1(doc, "ВВЕДЕНИЕ", page_break=True)
    add_body_p(
        doc,
        "Цифровая трансформация высшего образования требует перехода от разрозненных веб-порталов и бумажного документооборота к единым мобильным сервисам, доступным обучающимся в режиме реального времени. В НАО «Казахский агротехнический исследовательский университет имени С. Сейфуллина» (КазАТИУ) ежегодно обучаются тысячи студентов, которым ежедневно необходим оперативный доступ к расписанию занятий, уведомлениям об изменениях, навигации по учебным корпусам и подаче электронных обращений в Центр обслуживания студентов (ЦОС)."
    )
    add_body_p(
        doc,
        "Проблема проекта заключается в фрагментированности университетских цифровых каналов: расписание, объявления деканатов и подача заявок на справки распределены между различными веб-системами и мессенджерами, не оптимизированы под мобильные устройства и приводят к очередям в ЦОС, потере важных уведомлений и затруднённой ориентации первокурсников на территории кампуса."
    )
    add_body_p(
        doc,
        "Цель проекта — организовать разработку единого мобильного приложения цифрового кампуса «Seifullin Campus» для оперативного доступа студентов к основным сервисам университета в установленные сроки и бюджет."
    )
    add_body_p(
        doc,
        "Для достижения поставленной цели в рамках проектного экзамена решаются следующие задачи:"
    )
    add_bullet_p(doc, "", "сформировать бизнес-обоснование, устав проекта, границы и измеримые критерии успеха;")
    add_bullet_p(doc, "", "провести анализ заинтересованных сторон и распределить зоны ответственности по матрице RACI;")
    add_bullet_p(doc, "", "определить целевых пользователей, функциональные и нефункциональные требования, сформировать и приоритизировать Product Backlog;")
    add_bullet_p(doc, "", "разработать иерархическую структуру работ (WBS), дорожную карту, календарный план и план релизов;")
    add_bullet_p(doc, "", "обосновать гибридную методологию управления, состав команды, расчёт бюджета и инфраструктуры;")
    add_bullet_p(doc, "", "разработать план коммуникаций, критерии качества, реестр рисков, рабочий прототип и аналитический дашборд мониторинга проекта в Power BI.")
    add_body_p(
        doc,
        "Объектом проектирования выступают процессы цифрового взаимодействия студентов с учебными и административными службами университета. Предметом проектирования является комплекс управленческой документации, аналитическая модель контроля IT-проекта и рабочий программный прототип мобильного приложения цифрового кампуса."
    )
    add_body_p(
        doc,
        "Ожидаемая ценность проекта состоит в сокращении времени получения типовых студенческих справок не менее чем на 50% (в ходе пилотного внедрения достигнуто снижение с 72 ч до 2,4 ч), снижении нагрузки на очную очередь ЦОС не менее чем на 35% и охвате не менее 70% студентов дневного отделения в первый семестр после запуска. В работе применяются стандарты управления проектами PMBOK 7th Edition [1], ISO 21502:2020 [2], фреймворк Scrum [3, 4], метод приоритизации MoSCoW и средства бизнес-аналитики Microsoft Power BI [10]."
    )

    # 4. Раздел 1
    add_h1(doc, "1 БИЗНЕС-ОБОСНОВАНИЕ, УСТАВ ПРОЕКТА И ЗАИНТЕРЕСОВАННЫЕ СТОРОНЫ", page_break=True)
    add_h2(doc, "1.1 Бизнес-обоснование и устав проекта")
    add_body_p(
        doc,
        "В текущем состоянии (модель As-Is) информационное обслуживание студентов осуществляется через несколько несвязанных каналов: веб-портал АИС «Platonus», официальный сайт университета, чаты старост в мессенджерах и очное обращение в Центр обслуживания студентов (ЦОС). В результате студенты тратят от 15 до 40 минут на подачу заявки на типовую справку, пропускают оперативные переносы аудиторий, а первокурсники испытывают сложности с поиском корпусов и кабинетов."
    )
    add_body_p(
        doc,
        "Внедрение единого кроссплатформенного мобильного приложения «Seifullin Campus» (модель To-Be) объединяет четыре базовых модуля — актуальное расписание с офлайн-кэшем, адресные push-уведомления, интерактивную навигацию по кампусу и подачу электронных обращений с отслеживанием статуса и выгрузкой PDF-справки с QR-кодом. С экономической и организационной точки зрения проект позволяет перевести до 60–84% рутинных обращений в цифровой формат и сформировать масштабируемую платформу для последующего подключения сервисов библиотеки, общежитий и LMS."
    )
    add_body_p(
        doc,
        "Ключевые параметры инициативы зафиксированы в уставе проекта, представленном в таблице 1, в соответствии с рекомендациями стандарта PMBOK [1] и ISO 21502:2020 [2]."
    )

    add_styled_table(
        doc,
        "Таблица 1 — Устав IT-проекта «Создание мобильного приложения цифрового кампуса «Seifullin Campus»»",
        ["Элемент устава", "Содержание"],
        [
            ["Наименование проекта", "Создание мобильного приложения цифрового кампуса «Seifullin Campus»"],
            ["Заказчик и спонсор", "НАО «КазАТИУ им. С. Сейфуллина», Проректор по цифровизации и академическим вопросам"],
            ["Руководитель проекта", "Кузембаев Д.Р. (Project Manager)"],
            ["Бизнес-обоснование", "Устранение разрозненности студенческих сервисов, сокращение очных очередей в ЦОС и повышение оперативности информирования студентов"],
            ["Цель проекта (SMART)", "За 24 недели (12.01.2026 – 28.06.2026) в рамках бюджета 12 100 000 ₸ разработать, протестировать на пилотной группе (300 студентов) и запустить в эксплуатацию мобильное приложение и веб-кабинет ЦОС"],
            ["Границы (In-Scope)", "Авторизация по ИИН/ID и биометрии; расписание с офлайн-кэшем; центр push-уведомлений; интерактивная карта кампуса (6 объектов); модуль обращений в ЦОС и PDF с QR; веб-кабинет оператора ЦОС"],
            ["Вне границ (Out-of-Scope)", "Онлайн-оплата обучения; встроенная LMS-платформа; система контроля доступа (турникеты/NFC); модуль управления общежитиями (отнесены к Релизу 2.0)"],
            ["Обязательные результаты", "Устав проекта; Product Backlog (110 SP); WBS (5 фаз, 15 пакетов); календарный план (M1–M6); приложение и веб-кабинет ЦОС; эксплуатационная документация; дашборд в Power BI"],
            ["Ограничения", "Срок реализации — строго 24 недели (запуск до начала нового учебного года); бюджет — не более 12 100 000 ₸; обязательное соблюдение Закона РК «О персональных данных и их защите» [11]"],
            ["Допущения", "Департамент IT предоставит документацию и тестовый доступ к REST API расписания не позднее 4-й недели проекта; ЦОС согласует регламент электронных заявок до начала разработки"],
            ["Критерии успеха (KPI)", "1) Релиз в срок (SPI ≥ 0,95) и в бюджете (CPI ≥ 0,95); 2) Пилот ≥ 300 студентов, охваты ≥ 70% очной формы за семестр; 3) Снижение времени обработки справки ЦОС ≥ 50%; 4) Рейтинг ≥ 4,3 из 5,0; 5) Crash-Free Sessions ≥ 99,5%"],
        ],
        [5.0, 11.5],
        font_size_pt=11.0,
    )

    add_h2(doc, "1.2 Анализ заинтересованных сторон и матрица ответственности")
    add_body_p(
        doc,
        "Успешная реализация университетского IT-проекта напрямую зависит от согласованности интересов академических, административных и технических подразделений [6, 7]. В таблице 2 представлен реестр ключевых заинтересованных сторон, классифицированных по матрице «Влияние / Интерес»."
    )

    add_styled_table(
        doc,
        "Таблица 2 — Реестр заинтересованных сторон проекта",
        ["Заинтересованная сторона", "Тип", "Влияние", "Интерес", "Стратегия взаимодействия"],
        [
            ["Проректор по цифровизации (Спонсор)", "Внутренний", "Высокое", "Высокий", "Плотное управление: ежемесячный отчёт по вехам M1–M6, согласование бюджета и изменений"],
            ["Департамент IT и информационной безопасности", "Внутренний", "Высокое", "Средний", "Удовлетворение требований: согласование архитектуры, API расписания, ИБ и хостинга"],
            ["Студенческий офис (ЦОС) и деканаты", "Внутренний", "Среднее", "Высокий", "Информирование и вовлечение: согласование форм заявок, обучение операторов, участие в UAT"],
            ["Студенты (конечные пользователи)", "Внутренний", "Низкое", "Высокий", "Информирование и сбор обратной связи: UX-интервью, пилот (300 чел.), опросы CSAT"],
            ["Преподаватели и эдвайзеры", "Внутренний", "Низкое", "Средний", "Мониторинг: информирование о запуске сервиса уведомлений и актуальности расписания"],
            ["Команда разработки проекта", "Внутренний / Подряд", "Среднее", "Высокий", "Ежедневная операционная координация в рамках Scrum-церемоний и Sprint Review"],
            ["Площадки Apple App Store и Google Play", "Внешний", "Высокое", "Низкое", "Соблюдение гайдлайнов публикации и политики конфиденциальности для исключения отказов"],
        ],
        [4.0, 2.2, 1.9, 1.9, 6.5],
        font_size_pt=10.5,
        center_cols={1, 2, 3},
    )

    add_body_p(
        doc,
        "Для исключения дублирования функций и размывания ответственности между участниками проекта разработана матрица RACI (таблица 3), где R (Responsible) — исполнитель, A (Accountable) — утверждающий, C (Consulted) — консультирующий, I (Informed) — информируемый."
    )

    add_styled_table(
        doc,
        "Таблица 3 — Матрица распределения ответственности (RACI)",
        ["Этап / Пакет работ", "PM", "Спонсор", "Аналитик", "Деп. IT", "Dev/QA", "ЦОС"],
        [
            ["Разработка и утверждение устава проекта", "R", "A", "C", "C", "I", "I"],
            ["Сбор требований и формирование Product Backlog", "A", "I", "R", "C", "C", "C"],
            ["Проектирование архитектуры и интеграция API", "I", "I", "C", "A", "R", "I"],
            ["Разработка мобильного приложения и бэкенда", "A", "I", "C", "C", "R", "I"],
            ["Тестирование (QA) и приёмка (UAT)", "A", "I", "C", "C", "R", "R"],
            ["Публикация в сторах и опытная эксплуатация", "R", "A", "I", "C", "R", "I"],
            ["Мониторинг KPI и отчётность в Power BI", "A/R", "I", "C", "I", "I", "I"],
        ],
        [6.3, 1.7, 1.7, 1.7, 1.7, 1.7, 1.7],
        font_size_pt=10.5,
        center_cols={1, 2, 3, 4, 5, 6},
    )

    # 5. Раздел 2
    add_h1(doc, "2 ТРЕБОВАНИЯ К ПРОДУКТУ, PRODUCT BACKLOG И WBS", page_break=True)
    add_h2(doc, "2.1 Описание пользователей и требований к продукту")
    add_body_p(
        doc,
        "На этапе предпроектного обследования выделены четыре ролевые группы пользователей системы:"
    )
    add_bullet_p(doc, "Обучающиеся: ", "студенты бакалавриата и магистратуры (основная аудитория, ~10 000 пользователей) — просмотр расписания, получение уведомлений, навигация по кампусу, подача электронных обращений;")
    add_bullet_p(doc, "Операторы ЦОС: ", "сотрудники ЦОС (15–20 операторов) — обработка поступающих электронных заявок на справки, изменение статусов, отправка ответов студентам;")
    add_bullet_p(doc, "Модераторы факультетов: ", "сотрудники деканатов — рассылка адресных уведомлений по курсам и академическим группам;")
    add_bullet_p(doc, "Администраторы системы: ", "сотрудники Департамента IT — управление учётными записями, мониторинг API-интеграций и актуализация карт корпусов.")

    add_body_p(
        doc,
        "Функциональные требования к мобильному приложению сгруппированы по пяти модулям: (1) авторизация по университетскому ID/ИИН с поддержкой биометрии; (2) динамическое расписание с фильтрацией по дням, неделям, преподавателям и отметками об изменениях; (3) центр push-уведомлений с категориями (Учёба, ЦОС, Мероприятия) и историей сообщений; (4) интерактивная карта кампуса с поиском корпусов, аудиторий, столовой, библиотеки и построением маршрута; (5) сервис электронных обращений (справка с места учёбы, транскрипт, заявление на пересдачу, обходной лист) с отслеживанием статуса и выгрузкой готового PDF с QR-кодом."
    )
    add_body_p(
        doc,
        "Нефункциональные требования определяют эксплуатационную надёжность и безопасность решения:"
    )
    add_bullet_p(doc, "Производительность: ", "время отклика REST API не более 300 мс при одновременной нагрузке до 1 500 активных пользователей; холодный запуск приложения не более 2,5 секунд;")
    add_bullet_p(doc, "Надёжность и офлайн-режим: ", "доступность серверной части не ниже 99,5% (SLA); кэширование последнего загруженного расписания и схемы корпусов для работы в офлайн-режиме;")
    add_bullet_p(doc, "Информационная безопасность: ", "передача данных строго по TLS 1.3, аутентификация по OAuth 2.0 / JWT, хранение персональных данных на серверах на территории Республики Казахстан в соответствии с Законом РК № 94-V [11];")
    add_bullet_p(doc, "Совместимость и локализация: ", "кроссплатформенная поддержка iOS 15.0+ и Android 10.0+ (а также режим Mobile-First PWA); двуязычный интерфейс (казахский и русский языки).")
    add_body_p(
        doc,
        "Критерием приёмки (Definition of Done) для каждой пользовательской истории является прохождение код-ревью, покрытие критической бизнес-логики автотестами не менее 80%, отсутствие дефектов уровня Blocker и Critical, а также подтверждение работоспособности на реальных устройствах представителем заказчика."
    )

    add_h2(doc, "2.2 Product Backlog и приоритизация функций")
    add_body_p(
        doc,
        "Для гибкого управления содержанием продукта сформирован Product Backlog, приоритизированный по методу MoSCoW (Must Have, Should Have, Could Have, Won't Have) с оценкой трудоёмкости в Story Points (SP) по шкале Фибоначчи [4, 8]. Общий объём бэклога составляет 110 SP (таблица 4)."
    )

    add_styled_table(
        doc,
        "Таблица 4 — Product Backlog мобильного приложения цифрового кампуса",
        ["ID", "Модуль", "Описание функции (User Story)", "Приоритет", "SP", "Спринт / Релиз"],
        [
            ["US-01", "Авторизация", "Вход по университетскому ИИН/ID, выбор языка RU/KZ и JWT-сессия", "Must", "8", "Спринт 1 (MVP 1.0)"],
            ["US-02", "Профиль", "Цифровой профиль студента (ФИО, группа, факультет, GPA, ID-карта)", "Must", "5", "Спринт 1 (MVP 1.0)"],
            ["US-03", "Расписание", "Расписание группы по дням недели с подсветкой перенесённых пар", "Must", "13", "Спринт 2 (MVP 1.0)"],
            ["US-04", "Расписание", "Офлайн-кэш расписания и поиск по преподавателю и аудитории", "Should", "8", "Спринт 2 (MVP 1.0)"],
            ["US-05", "Уведомления", "Центр push-уведомлений с фильтрами и счётчиком непрочитанных", "Must", "13", "Спринт 3 (MVP 1.0)"],
            ["US-06", "Уведомления", "Лента объявлений деканата, ЦОС и студенческих мероприятий", "Should", "5", "Спринт 3 (MVP 1.0)"],
            ["US-07", "Навигация", "Интерактивная карта кампуса КазАТИУ (6 основных объектов)", "Must", "13", "Спринт 4 (MVP 1.0)"],
            ["US-08", "Навигация", "Поиск аудитории и пошаговый маршрут (корпус → этаж → кабинет)", "Should", "8", "Спринт 4 (MVP 1.0)"],
            ["US-09", "Обращения ЦОС", "Подача электронной заявки в ЦОС (справка, транскрипт, пересдача, обходной)", "Must", "13", "Спринт 5 (MVP 1.0)"],
            ["US-10", "Обращения ЦОС", "Трекер статусов заявки и генерация PDF-справки с QR-кодом", "Must", "8", "Спринт 5 (MVP 1.0)"],
            ["US-11", "Админ-панель", "Веб-кабинет оператора ЦОС (управление заявками и рассылка Push)", "Must", "13", "Спринт 6 (MVP 1.0)"],
            ["US-12", "Безопасность", "Вход по биометрии (Face ID / Touch ID) и подтверждение по OTP", "Could", "3", "Спринт 6 (Релиз 1.0)"],
            ["ИТОГО", "—", "12 пользовательских историй (Спринты 1–6: 34 + 39 + 37 SP)", "—", "110", "Релиз 1.0"],
        ],
        [1.5, 2.3, 6.6, 1.8, 1.2, 3.1],
        font_size_pt=10.5,
        center_cols={0, 3, 4},
        bold_last_row=True,
    )

    add_h2(doc, "2.3 Иерархическая структура работ (WBS)")
    add_body_p(
        doc,
        "Для полного охвата всех управленческих, инженерных и организационных работ выполнена декомпозиция проекта на 5 фаз верхнего уровня и 15 рабочих пакетов (таблица 5), полностью согласованная с аналитической моделью Power BI (таблица «WBS_Tasks»). Визуальная иерархия работ представлена на рисунке 1."
    )

    add_styled_table(
        doc,
        "Таблица 5 — Иерархическая структура работ (WBS) проекта",
        ["Код", "Наименование фазы / пакета работ", "Ожидаемый результат", "Сроки (даты)"],
        [
            ["1.0", "Инициация и проектирование", "Утверждённый пакет проектной и UX-документации (Веха M1)", "12.01–08.02"],
            ["1.1", "Устав проекта, стейкхолдеры и сбор требований", "Устав проекта, матрица стейкхолдеров и RACI", "12.01–25.01"],
            ["1.2", "ТЗ, архитектура и ER-модель базы данных", "Утверждённое ТЗ, спецификация OpenAPI (Swagger)", "19.01–01.02"],
            ["1.3", "UI/UX-прототип и дизайн-система Seifullin Campus", "Интерактивный UI/UX-макет в Figma (Веха M1)", "26.01–08.02"],
            ["2.0", "Инфраструктура и интеграция", "Готовые облачные среды и API-шлюз вуза (Веха M2)", "02.02–22.02"],
            ["2.1", "Развёртывание VPS, PostgreSQL, CI/CD, SSL и мониторинга", "Облачный контур Dev/Prod, SSL, резервное копирование", "02.02–15.02"],
            ["2.2", "Интеграционный шлюз: SSO, API расписания, Firebase/SMS", "Рабочие коннекторы расписания и push-шлюза (Веха M2)", "09.02–22.02"],
            ["3.0", "Итеративная разработка продукта (Спринты 1–6)", "Рабочий инкремент приложения и кабинета ЦОС (Вехи M3, M4)", "23.02–17.05"],
            ["3.1", "Спринт 1: Авторизация и профиль студента (US-01, US-02; 13 SP)", "Модули входа по ИИН/ID и цифрового профиля", "23.02–08.03"],
            ["3.2", "Спринт 2: Расписание, офлайн-кэш и поиск (US-03, US-04; 21 SP)", "Расписание с офлайн-кэшем и поиском аудиторий", "09.03–22.03"],
            ["3.3", "Спринт 3: Push-уведомления и лента объявлений (US-05, US-06; 18 SP)", "Центр Push-уведомлений (FCM/APNs) и лента новостей", "23.03–05.04"],
            ["3.4", "Спринт 4: Карта кампуса и маршруты (US-07, US-08; 21 SP)", "Интерактивная карта 6 корпусов, Beta-версия (Веха M3)", "06.04–19.04"],
            ["3.5", "Спринт 5: Заявки в ЦОС и PDF-справка с QR (US-09, US-10; 21 SP)", "Сервис обращений в ЦОС и генерация PDF с QR-кодом", "20.04–03.05"],
            ["3.6", "Спринт 6: Веб-кабинет ЦОС, биометрия и OTP (US-11, US-12; 16 SP)", "Кабинет оператора ЦОС, биометрия, Code Freeze (Веха M4)", "04.05–17.05"],
            ["4.0", "Тестирование и пилот 300 студентов", "Проверенный релиз-кандидат без критических багов (Веха M5)", "18.05–14.06"],
            ["4.1", "Системное, нагрузочное тестирование и аудит ПДн", "Отчёт QA и акт проверки защиты персональных данных", "18.05–31.05"],
            ["4.2", "Пилотный запуск (300 студентов) и приёмочное UAT", "Акт приёмочного тестирования UAT (Веха M5)", "01.06–14.06"],
            ["5.0", "Публикация и закрытие проекта", "Приложение в сторах и передача на поддержку (Веха M6)", "15.06–28.06"],
            ["5.1", "Публикация в App Store / Google Play и обучение ЦОС", "Опубликованные сборки и регламент работы операторов ЦОС", "15.06–21.06"],
            ["5.2", "Релиз 1.0, передача документации и закрытие проекта", "Акт ввода в эксплуатацию и итоговый отчёт (Веха M6)", "22.06–28.06"],
        ],
        [1.3, 6.7, 5.9, 2.6],
        font_size_pt=10.5,
        center_cols={0, 3},
    )

    add_figure(doc, DIAG_OUT / "fig1_wbs_tree.png", "Рисунок 1 — Иерархическая структура работ (WBS: 5 фаз и 15 пакетов)", width_cm=16.4)

    # 6. Раздел 3
    add_h1(doc, "3 КАЛЕНДАРНОЕ ПЛАНИРОВАНИЕ, РЕСУРСЫ И БЮДЖЕТ ПРОЕКТА", page_break=True)
    add_h2(doc, "3.1 Дорожная карта, календарный план и план релизов")
    add_body_p(
        doc,
        "Общая продолжительность проекта составляет 24 календарные недели (с 12 января по 28 июня 2026 года). Такой график позволяет завершить разработку, пилотное тестирование и публикацию в магазинах приложений до начала приёмной кампании и нового учебного года. Разработка ведётся двухнедельными спринтами со средней целевой скоростью команды (Velocity) 18–20 SP за спринт [8]."
    )
    add_body_p(
        doc,
        "Календарный план с указанием логических зависимостей (Finish-to-Start — FS), контрольных точек (Milestones M1–M6) и плана релизов приведён в таблице 6. Визуальная дорожная карта и диаграмма Ганта отображены на рисунке 2."
    )

    add_styled_table(
        doc,
        "Таблица 6 — Календарный план, зависимости и контрольные точки проекта",
        ["Этап / Спринт", "Календарные даты", "Длит.", "Завис.", "Контрольная точка / Релиз"],
        [
            ["1.0 Инициация и проектирование", "12.01 – 08.02.2026", "4 нед.", "—", "M1 (08.02): Утверждение Устава, ТЗ и прототипа Figma"],
            ["2.0 Инфраструктура и интеграция", "02.02 – 22.02.2026", "3 нед.", "1.2 (FS)", "M2 (22.02): Готовность серверов и API-шлюза АИС"],
            ["3.1–3.2 Спринты 1–2 (Авторизация, Расписание)", "23.02 – 22.03.2026", "4 нед.", "2.2 (FS)", "Релиз Alpha 0.1 (внутреннее демо 34 SP)"],
            ["3.3–3.4 Спринты 3–4 (Уведомления, Навигация)", "23.03 – 19.04.2026", "4 нед.", "3.2 (FS)", "M3 (19.04): Релиз Beta 0.5 (TestFlight / Firebase, +39 SP)"],
            ["3.5–3.6 Спринты 5–6 (Обращения, Кабинет ЦОС)", "20.04 – 17.05.2026", "4 нед.", "3.4 (FS)", "M4 (17.05): Code Freeze, готовность MVP (110 SP)"],
            ["4.1 Системное и нагрузочное тестирование", "18.05 – 31.05.2026", "2 нед.", "3.6 (FS)", "Протокол нагрузочного теста (3 000 RPS) и аудита ИБ"],
            ["4.2 Пилотное внедрение (300 студ.) и UAT", "01.06 – 14.06.2026", "2 нед.", "4.1 (FS)", "M5 (14.06): Подписание акта UAT с ЦОС и Деп. IT"],
            ["5.0 Публикация и закрытие проекта", "15.06 – 28.06.2026", "2 нед.", "4.2 (FS)", "M6 (28.06): Релиз 1.0 в сторах, передача документации"],
        ],
        [4.5, 3.2, 1.5, 1.7, 5.6],
        font_size_pt=10.5,
        center_cols={1, 2, 3},
    )

    add_figure(doc, DIAG_OUT / "fig2_gantt_roadmap.png", "Рисунок 2 — Дорожная карта и диаграмма Ганта проекта (24 недели, вехи M1–M6)", width_cm=16.4)

    add_h2(doc, "3.2 Организация команды, методология и оценка бюджета")
    add_body_p(
        doc,
        "Для управления проектом выбрана гибридная методология (Hybrid Project Management), сочетающая структурное планирование по стандарту PMBOK (устав, фиксированный бюджет, контрольные вехи, управление контрактами и ИБ) с гибкой итеративной разработкой по фреймворку Scrum [1, 3, 9]. Применение чистого Waterfall нецелесообразно из-за высокого риска уточнения UX-требований со стороны студентов, а чистый Agile не соответствует бюджетным и регламентным процедурам государственного вуза."
    )
    add_body_p(
        doc,
        "Выбранный технологический стек целевого промышленного решения ориентирован на снижение стоимости владения и скорость кроссплатформенной разработки: мобильное приложение реализуется на React Native (Expo + TypeScript) [12], серверная часть — на Node.js (NestJS) и PostgreSQL, контейнеризация — Docker Compose, push-уведомления — Firebase Cloud Messaging (FCM). Для демонстрации и апробации пользовательских сценариев на этапе защиты проекта создан интерактивный Mobile-First PWA-прототип на базе Next.js (App Router), TypeScript и Tailwind CSS с локальной синхронизацией веб-кабинета ЦОС и генерацией QR-справок, размещённый в репозитории GitHub (https://github.com/Gakuzya/CampusApp.git)."
    )
    add_body_p(
        doc,
        "Для реализации проекта формируется кросс-функциональная команда из 6 специалистов с комбинированной загрузкой (FTE). Расчёт фонда оплаты труда (ФОТ) выполнен исходя из среднерыночных ставок IT-специалистов в г. Астане на 2026 год и приведён в таблице 7."
    )

    add_styled_table(
        doc,
        "Таблица 7 — Расчёт фонда оплаты труда команды проекта",
        ["Роль в проекте", "Загрузка (FTE)", "Ставка (₸/мес.)", "Срок (мес.)", "Сумма (₸)"],
        [
            ["Руководитель проекта (Project Manager)", "0,5", "600 000", "6", "1 800 000"],
            ["Бизнес- и системный аналитик", "0,5", "500 000", "4", "1 000 000"],
            ["UI/UX-дизайнер", "0,5", "450 000", "2", "450 000"],
            ["Mobile-разработчик (React Native / Expo)", "1,0", "650 000", "5", "3 250 000"],
            ["Backend-разработчик (Node.js / PostgreSQL)", "1,0", "650 000", "5", "3 250 000"],
            ["Инженер по тестированию (QA Engineer)", "0,5", "450 000", "3", "675 000"],
            ["ИТОГО ФОТ", "4,0", "—", "—", "10 425 000"],
        ],
        [6.3, 2.4, 2.8, 2.2, 2.8],
        font_size_pt=11.0,
        center_cols={1, 2, 3, 4},
        bold_last_row=True,
    )

    add_styled_table(
        doc,
        "Таблица 8 — Сводный бюджет IT-проекта",
        ["№", "Статья затрат", "Сумма (₸)", "Доля"],
        [
            ["1", "Фонд оплаты труда проектной команды (таблица 7)", "10 425 000", "86,2%"],
            ["2", "Облачная инфраструктура (VPS 4 vCPU / 8 GB RAM, 6 мес.)", "180 000", "1,5%"],
            ["3", "Управляемая СУБД PostgreSQL и резервное копирование (6 мес.)", "150 000", "1,2%"],
            ["4", "Лицензии публикаций (Apple Developer Program, Google Play Console)", "63 000", "0,5%"],
            ["5", "Сервисы push-уведомлений (Firebase) и SMS-шлюз (OTP)", "120 000", "1,0%"],
            ["6", "Доменное имя, SSL-сертификаты и системы мониторинга", "62 000", "0,5%"],
            ["7", "Итого прямые затраты (Базовый бюджет)", "11 000 000", "90,9%"],
            ["8", "Резерв на непредвиденные риски (10% от прямых затрат)", "1 100 000", "9,1%"],
            ["ИТОГО", "Общий бюджет проекта", "12 100 000", "100,0%"],
        ],
        [1.5, 9.7, 3.1, 2.2],
        font_size_pt=11.0,
        center_cols={0, 2, 3},
        bold_last_row=True,
    )

    add_body_p(
        doc,
        "Таким образом, общий бюджет проекта составляет 12 100 000 ₸ (с учётом 10%-го резерва на риски), что укладывается в установленное уставом ограничение в 12 100 000 ₸. Основная доля расходов (86,2%) приходится на оплату труда команды разработки, тогда как инфраструктурные и лицензионные затраты минимизированы за счёт использования открытого технологического стека."
    )

    # 7. Раздел 4
    add_h1(doc, "4 УПРАВЛЕНИЕ РИСКАМИ, КАЧЕСТВОМ, КОММУНИКАЦИЯМИ И POWER BI", page_break=True)
    add_h2(doc, "4.1 План коммуникаций и управление качеством")
    add_body_p(
        doc,
        "Прозрачность хода проекта обеспечивается регламентированной системой коммуникаций (таблица 9), связывающей команду разработки, ЦОС, Департамент IT и спонсора проекта [5, 6]."
    )

    add_styled_table(
        doc,
        "Таблица 9 — План коммуникаций проекта",
        ["Мероприятие", "Участники", "Периодичность", "Канал", "Выходной артефакт"],
        [
            ["Daily Stand-up", "Команда разработки, PM", "Ежедневно (15 мин)", "Discord / Telegram", "Обновление статусов на доске задач"],
            ["Sprint Planning & Review", "Команда, PM, Аналитик, ЦОС", "Раз в 2 недели", "MS Teams / Очно", "План спринта, протокол демо инкремента"],
            ["Управляющий комитет", "Спонсор, PM, Деп. IT", "Ежемесячно", "Очно + Power BI", "Отчёт по вехам, бюджету (CPI/SPI), рискам"],
            ["Техническая синхронизация", "Backend Dev, Деп. IT", "Еженедельно", "Jira / Slack", "Лог интеграции API и замечаний ИБ"],
            ["Сбор обратной связи пилота", "Студенты-пилоты (300), QA, UX", "На этапе 4.2", "Google Forms / In-App", "Реестр багов и UX-улучшений"],
        ],
        [3.1, 3.3, 2.6, 2.9, 4.6],
        font_size_pt=10.5,
    )

    add_body_p(
        doc,
        "Управление качеством охватывает как процессы разработки, так и характеристики готового продукта. Установлены следующие измеримые метрики качества:"
    )
    add_bullet_p(doc, "", "покрытие серверного кода модульными и интеграционными тестами — не менее 80%;")
    add_bullet_p(doc, "", "количество критических и блокирующих дефектов (Blocker / Critical) на момент релиза — 0;")
    add_bullet_p(doc, "", "доля сессий без аварийного завершения (Crash-Free Sessions) — не менее 99,5% (факт пилота — 99,6%);")
    add_bullet_p(doc, "", "среднее время отклика ключевых API-запросов (расписание, подача заявки) — не более 300 мс;")
    add_bullet_p(doc, "", "успешное прохождение приёмочного тестирования (UAT) операторами ЦОС и фокус-группой из 300 студентов с индексом удовлетворённости CSAT ≥ 85% (факт пилота — 4,7 из 5,0).")

    add_h2(doc, "4.2 Реестр и матрица рисков")
    add_body_p(
        doc,
        "Идентификация и количественная оценка рисков проведены по 5-балльной шкале вероятности (P) и степени влияния (I), где индекс риска рассчитывается как произведение R = P × I [1, 7]. При индексе R ≥ 12 риск относится к критической/высокой зоне и требует обязательных превентивных мер (таблица 10). Распределение рисков по матрице 5×5 представлено на рисунке 3."
    )

    add_styled_table(
        doc,
        "Таблица 10 — Реестр рисков IT-проекта и план реагирования",
        ["Код", "Описание риска", "P", "I", "P×I", "Стратегия и меры реагирования", "Владелец"],
        [
            ["R-01", "Задержка предоставления API расписания со стороны Департамента IT", "4", "5", "20", "Снижение: разработка mock-API со 2-й недели; эскалация на спонсора при задержке > 5 дней", "Backend Dev / PM"],
            ["R-02", "Расширение требований (Scope Creep) от деканатов в ходе разработки", "4", "4", "16", "Уклонение / Контроль: жёсткий Change Control Board, фиксация бэклога 110 SP, вынос новых идей в Релиз 2.0", "PM / Аналитик"],
            ["R-03", "Задержка модерации или отказ сборки в Apple App Store", "3", "4", "12", "Снижение: ранняя подача тестовой сборки (TestFlight) на 14-й неделе; проверка гайдлайнов Apple", "Mobile Dev"],
            ["R-04", "Пиковая перегрузка сервера в первую неделю учебного семестра", "3", "4", "12", "Снижение: нагрузочное тестирование на 3 000 RPS; кэширование Redis и масштабирование VPS", "Backend Dev / QA"],
            ["R-05", "Угроза утечки персональных данных студентов (ПДн)", "2", "5", "10", "Уклонение: шифрование TLS 1.3, аудит ИБ, минимизация хранимых ПДн, серверы в РК [11]", "Backend Dev / ИБ"],
            ["R-06", "Временная недоступность ключевого разработчика", "2", "4", "8", "Передача / Буфер: кросс-ревью кода, документация в GitHub, резервный пул поддержки", "Project Manager"],
            ["R-07", "Слабый сигнал мобильного интернета в корпусах кампуса", "4", "2", "8", "Снижение: офлайн-режим расписания и схемы корпусов с фоновой синхронизацией (US-04)", "Mobile Dev"],
            ["R-08", "Низкая активность перехода студентов с очной очереди в приложение", "3", "3", "9", "Снижение: QR-стенды в корпусах и ЦОС, пилот с 300 амбассадорами, формат digital-first", "Аналитик / ЦОС"],
        ],
        [1.1, 4.7, 0.8, 0.8, 1.0, 5.7, 2.4],
        font_size_pt=10.0,
        center_cols={0, 2, 3, 4},
    )

    add_figure(doc, DIAG_OUT / "fig3_risk_matrix.png", "Рисунок 3 — Матрица рисков проекта 5×5 (Вероятность × Влияние)", width_cm=16.4)

    add_h2(doc, "4.3 Аналитический дашборд мониторинга проекта в Power BI")
    add_body_p(
        doc,
        "Для оперативного контроля сроков, бюджета, прогресса спринтов и рисков разработана аналитическая модель в Microsoft Power BI [10]. Источником данных служит структурированная книга Excel «Seifullin_Campus_PowerBI_Data.xlsx» (и набор CSV-выгрузок в UTF-8-SIG), состоящая из шести взаимосвязанных таблиц: «WBS_Tasks» (15 пакетов работ, план/факт), «Sprints_Backlog» (12 историй, 110 SP), «Burndown_Weekly» (понедельное сгорание W06–W18), «Budget_Plan_Fact» (помесячное освоение 12 100 000 ₸), «Risks_Register» (R-01..R-08) и «KPI_Metrics» (метрики пилота и качества)."
    )
    add_body_p(
        doc,
        "В модели данных реализованы расчётные меры на языке DAX на основе метода освоенного объёма (Earned Value Management — EVM) [1, 6]:"
    )
    add_bullet_p(doc, "SPI (Schedule Performance Index): ", "индекс выполнения сроков SPI = DIVIDE([Earned Value (EV)], [Baseline Budget PV], 0) — целевое значение ≥ 0,95 (факт = 1,02);")
    add_bullet_p(doc, "CPI (Cost Performance Index): ", "индекс выполнения стоимости CPI = DIVIDE([Earned Value (EV)], [Actual Cost (AC)], 0) — целевое значение ≥ 0,95 (факт = 1,00);")
    add_bullet_p(doc, "Backlog Progress (%): ", "процент готовности бэклога = DIVIDE(SUM(Sprints_Backlog[SP_Fact]), SUM(Sprints_Backlog[SP_Plan]), 0) — факт 100% (110 / 110 SP);")
    add_bullet_p(doc, "Budget Variance (₸): ", "экономия/отклонение бюджета = [Total Budget (BAC)] - [Actual Cost (AC)] = 863 000 ₸ (неизрасходованный остаток резерва).")
    add_body_p(
        doc,
        "Интерактивный дашборд включает верхнюю панель KPI-карточек, график сгорания спринтов (Sprint Burn-down Chart), помесячную гистограмму план/факт бюджета, прогресс фаз WBS и рейтинг рисков (рисунок 4). Экранные формы разработанного мобильного прототипа представлены на рисунке 5, а веб-кабинет оператора ЦОС — на рисунке 6."
    )

    add_figure(doc, DIAG_OUT / "fig4_powerbi_dashboard.png", "Рисунок 4 — Аналитический дашборд мониторинга проекта в Power BI", width_cm=16.4)
    add_figure(doc, DIAG_OUT / "fig5_app_screens.png", "Рисунок 5 — Интерфейс мобильного прототипа «Seifullin Campus» (режим 390×844)", width_cm=16.4)
    add_figure(doc, DIAG_OUT / "fig6_admin_panel.png", "Рисунок 6 — Веб-кабинет оператора ЦОС и центр Push-рассылок (/admin)", width_cm=16.4)

    # 8. Заключение (на одной странице!)
    add_h1(doc, "ЗАКЛЮЧЕНИЕ", page_break=True)
    add_body_p(
        doc,
        "В ходе выполнения проектного экзамена разработан целостный пакет управленческой документации, аналитическая модель контроля IT-проекта и рабочий прототип мобильного приложения цифрового кампуса «Seifullin Campus» для НАО «КазАТИУ имени С. Сейфуллина». Поставленная цель проекта достигнута, а все задачи технического задания выполнены в полном объёме."
    )
    add_body_p(
        doc,
        "По итогам проектирования получены следующие практические результаты:"
    )
    add_bullet_p(doc, "", "сформировано бизнес-обоснование и утверждена структура устава проекта с измеримыми критериями успеха (сокращение времени обработки справок ЦОС более чем на 50%, охват не менее 70% студентов);")
    add_bullet_p(doc, "", "выполнен анализ 7 групп заинтересованных сторон и распределены полномочия по матрице RACI;")
    add_bullet_p(doc, "", "сформулированы функциональные и нефункциональные требования, составлен приоритизированный Product Backlog из 12 пользовательских историй общим объёмом 110 Story Points;")
    add_bullet_p(doc, "", "построена иерархическая структура работ (WBS) из 5 фаз и 15 пакетов работ, а также календарный план на 24 недели (12.01.2026 – 28.06.2026) с 6 контрольными вехами (M1–M6);")
    add_bullet_p(doc, "", "обоснована гибридная методология (PMBOK + Scrum), сформирована команда из 6 специалистов и рассчитан бюджет проекта в размере 12 100 000 ₸ с учётом 10%-го резерва на риски;")
    add_bullet_p(doc, "", "разработаны план коммуникаций, критерии качества, реестр из 8 проектных рисков, аналитический дашборд в Power BI на базе EVM (CPI = 1,00; SPI = 1,02) и рабочий прототип PWA-приложения с веб-кабинетом ЦОС.")
    add_body_p(
        doc,
        "Основными ограничениями проекта являются зависимость от сроков предоставления API со стороны университетской АИС и необходимость строгого соблюдения требований информационной безопасности при обработке ПДн. В качестве направлений дальнейшего развития (Релиз 2.0) предусмотрены интеграция с LMS, цифровой студенческий билет (QR/NFC) для турникетов, модуль общежитий и онлайн-оплата услуг."
    )

    # 9. Список литературы
    add_h1(doc, "СПИСОК ИСПОЛЬЗОВАННОЙ ЛИТЕРАТУРЫ", page_break=True)
    refs = [
        "1. Project Management Institute. A Guide to the Project Management Body of Knowledge (PMBOK Guide). 7th ed. — Newtown Square: PMI, 2021. — 370 p.",
        "2. ISO 21502:2020. Project, programme and portfolio management — Guidance on project management. — Geneva: International Organization for Standardization, 2020. — 52 p.",
        "3. Schwaber K., Sutherland J. The Scrum Guide. The Definitive Guide to Scrum: The Rules of the Game. — Scrum.org, 2020. — 14 p.",
        "4. Project Management Institute, Agile Alliance. Agile Practice Guide. — Newtown Square: PMI, 2017. — 184 p.",
        "5. AXELOS. Managing Successful Projects with PRINCE2. 7th ed. — London: TSO, 2023. — 360 p.",
        "6. Kerzner H. Project Management: A Systems Approach to Planning, Scheduling, and Controlling. 13th ed. — Hoboken: Wiley, 2022. — 816 p.",
        "7. Schwalbe K. Information Technology Project Management. 9th ed. — Boston: Cengage Learning, 2019. — 640 p.",
        "8. Cohn M. Agile Estimating and Planning. — Upper Saddle River: Prentice Hall, 2005. — 368 p.",
        "9. Wysocki R. K. Effective Project Management: Traditional, Agile, Extreme, Hybrid. 8th ed. — Indianapolis: Wiley, 2019. — 672 p.",
        "10. Microsoft. Power BI documentation [Электронный ресурс]. — URL: https://learn.microsoft.com/power-bi/ (дата обращения: 15.05.2026).",
        "11. Закон Республики Казахстан от 21 мая 2013 года № 94-V «О персональных данных и их защите» (с изменениями и дополнениями) [Электронный ресурс]. — URL: https://adilet.zan.kz/rus/docs/Z1300000094 (дата обращения: 15.05.2026).",
        "12. React Native & Expo Documentation [Электронный ресурс]. — URL: https://docs.expo.dev/ (дата обращения: 15.05.2026).",
    ]
    for ref in refs:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pf = p.paragraph_format
        pf.line_spacing = 1.45
        pf.space_before = Pt(0)
        pf.space_after = Pt(4)
        pf.first_line_indent = Cm(0)
        pf.left_indent = Cm(0.8)
        pf.first_line_indent = Cm(-0.8)
        r = p.add_run(ref)
        set_run_font(r, size_pt=13.5)

    # 10. Приложение А
    add_h1(doc, "ПРИЛОЖЕНИЕ А. Программно-аналитические артефакты проекта", page_break=True)
    add_body_p(
        doc,
        "Полный комплект исходного кода прототипа, скриптов генерации данных для Power BI и отчётных диаграмм размещён в открытом Git-репозитории проекта: https://github.com/Gakuzya/CampusApp.git."
    )
    add_styled_table(
        doc,
        "Таблица А.1 — Структура программно-аналитических артефактов «Seifullin Campus»",
        ["Директория / Файл", "Назначение и ключевое содержание"],
        [
            ["/app (Next.js App Router, TypeScript, Tailwind CSS)", "Рабочий PWA-прототип: экран входа (RU/KZ, группа 05-057-23-14), расписание с офлайн-кэшем, центр Push, SVG-карта 6 корпусов, заявки ЦОС с QR-PDF и веб-кабинет оператора (/admin)"],
            ["/analytics/project_source_of_truth.py", "Единый источник правды (24 нед., 110 SP, 15 пакетов WBS, бюджет 12 100 000 ₸, риски R-01..R-08)"],
            ["/analytics/Seifullin_Campus_PowerBI_Data.xlsx", "Сводная книга Excel (7 листов) с формулами EVM (CPI, SPI) и показателями KPI"],
            ["/analytics/csv/*.csv", "6 CSV-таблиц в кодировке UTF-8-SIG для прямого импорта в Power BI Desktop (WBS_Tasks, Sprints_Backlog, Burndown_Weekly, Budget_Plan_Fact, Risks_Register, KPI_Metrics)"],
            ["/analytics/POWER_BI_GUIDE.md", "Готовые формулы DAX (SPI, CPI, Backlog Progress %, Budget Variance) и схема 1-страничного дашборда"],
            ["/diagrams/output/*.png", "Иллюстрации 300 DPI для отчёта: WBS-дерево (рис. 1), диаграмма Ганта (рис. 2), матрица рисков 5×5 (рис. 3), дашборд Power BI (рис. 4), экраны приложения (рис. 5–6)"],
        ],
        [5.5, 11.0],
        font_size_pt=10.5,
    )

    doc.save(OUT_DOCX)
    print(f"[DOCX] Saved {OUT_DOCX}")


if __name__ == "__main__":
    main()
