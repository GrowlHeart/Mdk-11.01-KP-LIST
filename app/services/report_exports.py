from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

from app.services.report_service import LoanReport


HEADERS = ("№", "Читатель", "Книга", "Выдана", "Возвращена", "Состояние")


def report_values(report: LoanReport):
    for number, row in enumerate(report.rows, 1):
        yield (str(number), row["reader"], row["book"],
               row["borrowed_at"].strftime("%d.%m.%Y %H:%M"),
               row["returned_at"].strftime("%d.%m.%Y %H:%M") if row["returned_at"] else "—",
               "Возвращена" if row["returned_at"] else "На руках")


def text_report(report: LoanReport) -> bytes:
    rows = [HEADERS, *list(report_values(report))]
    rows = [[" ".join(value.split()) for value in row] for row in rows]
    widths = [max(len(row[column]) for row in rows) for column in range(len(HEADERS))]
    lines = ["Отчёт по выдачам книг", f"Период: {report.start:%d.%m.%Y} — {report.end:%d.%m.%Y}", ""]
    lines += [" | ".join(value.ljust(widths[i]) for i, value in enumerate(row)) for row in rows]
    if not report.rows:
        lines.append("За выбранный период выдач нет.")
    return "\r\n".join(lines).encode("utf-8-sig")


def word_report(report: LoanReport) -> bytes:
    from docx import Document
    from docx.enum.section import WD_ORIENT
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor

    doc = Document()
    section = doc.sections[0]
    section.orientation = WD_ORIENT.LANDSCAPE
    section.page_width, section.page_height = Cm(29.7), Cm(21)
    section.top_margin = section.bottom_margin = section.left_margin = section.right_margin = Cm(1.5)
    for name in ("Normal",):
        style = doc.styles[name]
        style.font.name = "Times New Roman"
        style.font.color.rgb = RGBColor(0, 0, 0)
    doc.styles["Normal"].font.size = Pt(12)
    doc.add_paragraph("Отчёт по выдачам книг")
    doc.add_paragraph(f"Период: {report.start:%d.%m.%Y} — {report.end:%d.%m.%Y}")
    if report.rows:
        table = doc.add_table(rows=1, cols=len(HEADERS))
        table.style = 'Table Grid'
        table.autofit = False
        for column, width in zip(table.columns, (1.2, 5, 8.5, 4, 4, 4)):
            column.width = Cm(width)
        repeat = OxmlElement('w:tblHeader')
        table.rows[0]._tr.get_or_add_trPr().append(repeat)
        for cell, value in zip(table.rows[0].cells, HEADERS):
            cell.text = value
        for values in report_values(report):
            for cell, value in zip(table.add_row().cells, values):
                cell.text = value
        for index, row in enumerate(table.rows):
            for cell, width in zip(row.cells, (1.2, 5, 8.5, 4, 4, 4)):
                cell.width = Cm(width)
                for paragraph in cell.paragraphs:
                    paragraph.paragraph_format.space_after = Pt(4)
                    for run in paragraph.runs:
                        run.font.size = Pt(11)
                        run.bold = index == 0
    else:
        doc.add_paragraph("За выбранный период выдач нет.")
    output = BytesIO()
    doc.save(output)
    return output.getvalue()


def pdf_report(report: LoanReport) -> bytes:
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import LongTable, Paragraph, SimpleDocTemplate, Spacer, TableStyle

    if "ListReport" not in pdfmetrics.getRegisteredFontNames():
        font = Path(__file__).resolve().parents[1] / 'static/fonts/DejaVuSans.ttf'
        pdfmetrics.registerFont(TTFont('ListReport', str(font)))
    body = ParagraphStyle('ReportBody', fontName='ListReport', fontSize=10, leading=14, alignment=TA_LEFT)
    title = ParagraphStyle('ReportTitle', parent=body, fontSize=12, leading=16, spaceAfter=10)
    output = BytesIO()
    document = SimpleDocTemplate(output, pagesize=landscape(A4), leftMargin=15*mm,
                                 rightMargin=15*mm, topMargin=15*mm, bottomMargin=15*mm,
                                 title='ЛИСТ — отчёт по выдачам', author='Библиотека ЛИСТ')
    story = [Paragraph('Отчёт по выдачам книг', title),
             Paragraph(f'Период: {report.start:%d.%m.%Y} — {report.end:%d.%m.%Y}', body),
             Spacer(1, 5*mm)]
    if report.rows:
        data = [[Paragraph(escape(value), body) for value in HEADERS]]
        data.extend([[Paragraph(escape(value).replace('\n', '<br/>'), body) for value in values] for values in report_values(report)])
        table = LongTable(data, colWidths=[w*mm for w in (12, 50, 85, 40, 40, 40)], repeatRows=1, splitInRow=1)
        table.setStyle(TableStyle([('GRID', (0,0), (-1,-1), .5, colors.black),
                                   ('VALIGN', (0,0), (-1,-1), 'TOP'),
                                   ('LEFTPADDING', (0,0), (-1,-1), 6), ('RIGHTPADDING', (0,0), (-1,-1), 6),
                                   ('TOPPADDING', (0,0), (-1,-1), 6), ('BOTTOMPADDING', (0,0), (-1,-1), 6)]))
        story.append(table)
    else:
        story.append(Paragraph('За выбранный период выдач нет.', body))
    document.build(story)
    return output.getvalue()
