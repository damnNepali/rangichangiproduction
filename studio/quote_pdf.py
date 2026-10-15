"""Build a quotation as an A4 PDF with ReportLab (pure Python, no system libraries needed)."""
from io import BytesIO
from xml.sax.saxutils import escape

from django.conf import settings
from django.contrib.staticfiles import finders
from reportlab.lib import colors
from reportlab.lib.enums import TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Image, KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from . import bs as B
from .templatetags.rc import npr

INK = colors.HexColor("#1d1d1f")
MUTE = colors.HexColor("#6e6e73")
LINE = colors.HexColor("#e5e2dc")
SOFT = colors.HexColor("#f7f5f1")
GOLD = colors.HexColor("#a8865a")

BASE = ParagraphStyle("base", fontName="Helvetica", fontSize=9.5, leading=13.5, textColor=INK)
SMALL = ParagraphStyle("small", parent=BASE, fontSize=8.5, leading=12, textColor=MUTE)
LABEL = ParagraphStyle("label", parent=BASE, fontName="Helvetica-Bold", fontSize=7.5, leading=10, textColor=GOLD)
H1 = ParagraphStyle("h1", parent=BASE, fontName="Helvetica-Bold", fontSize=24, leading=28)
H2 = ParagraphStyle("h2", parent=BASE, fontName="Helvetica-Bold", fontSize=11.5, leading=15, spaceBefore=4, spaceAfter=6, leftIndent=0)
BOLD = ParagraphStyle("bold", parent=BASE, fontName="Helvetica-Bold")
RIGHT = ParagraphStyle("right", parent=BASE, alignment=TA_RIGHT)
RIGHT_SMALL = ParagraphStyle("rsmall", parent=SMALL, alignment=TA_RIGHT)


def P(text, style=BASE):
    return Paragraph(escape(str(text or "")).replace("\n", "<br/>"), style)


def M(markup, style=BASE):
    """A paragraph whose text already contains ReportLab markup (escape any user text first)."""
    return Paragraph(markup, style)


def _date(d, fmt="%d %b %Y"):
    """Nepali date first, English date after: 29 Asoj 2083 B.S. (15 Oct 2026)"""
    return f"{B.fmt_en(d)} B.S. ({d.strftime(fmt)})" if d else "-"


def build_quotation_pdf(q):
    buf = BytesIO()
    studio = settings.STUDIO
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=16 * mm, rightMargin=16 * mm, topMargin=14 * mm,
                            bottomMargin=16 * mm, title=f"Quotation {q.number}", author=studio["name"])
    width = A4[0] - 32 * mm
    story = []

    # Header: logo and studio details
    logo_path = finders.find("img/logo.png")
    logo = Image(logo_path, width=38 * mm, height=38 * mm * 265 / 420) if logo_path else P(studio["name"], H2)
    if logo_path:  # the logo file is square with white margins; keep its real ratio
        from PIL import Image as PILImage
        w, h = PILImage.open(logo_path).size
        logo = Image(logo_path, width=34 * mm, height=34 * mm * h / w)
    studio_lines = [P(studio["name"], ParagraphStyle("sn", parent=BOLD, alignment=TA_RIGHT, fontSize=11)),
                    P(studio["address"], RIGHT_SMALL), P(f"{studio['phone']}  ·  {studio['site']}", RIGHT_SMALL)]
    if studio.get("email"):
        studio_lines.append(P(studio["email"], RIGHT_SMALL))
    if studio.get("pan"):
        studio_lines.append(P(f"PAN {studio['pan']}", RIGHT_SMALL))
    head = Table([[logo, studio_lines]], colWidths=[width * .45, width * .55])
    head.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                              ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
    story += [head, Spacer(1, 4 * mm)]
    rule = Table([[""]], colWidths=[width], rowHeights=[1.2])
    rule.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), GOLD)]))
    story += [rule, Spacer(1, 6 * mm)]

    # Title block
    meta = [[P("QUOTATION NO.", LABEL), P(q.number, BOLD)], [P("DATE", LABEL), P(_date(q.issued))]]
    if q.valid_until:
        meta.append([P("VALID UNTIL", LABEL), P(_date(q.valid_until))])
    meta_t = Table(meta, colWidths=[26 * mm, 48 * mm])
    meta_t.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
                                ("TOPPADDING", (0, 0), (-1, -1), 1), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    title = Table([[[P("Quotation", H1), Spacer(1, 2), P(q.title, SMALL)], meta_t]], colWidths=[width - 74 * mm, 74 * mm])
    title.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                               ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
    story += [title, Spacer(1, 6 * mm)]

    # Client and wedding details
    client = [P("PREPARED FOR", LABEL), Spacer(1, 2), P(q.client_name, BOLD), P(q.phone)]
    if q.email:
        client.append(P(q.email))
    if q.address:
        client.append(P(q.address, SMALL))
    details = [P("DETAILS", LABEL), Spacer(1, 2)]
    if q.side != "na":
        details.append(M(f"<b>{escape(q.get_side_display())}</b>"))
    if q.couple:
        details.append(P(f"Couple: {q.couple}"))
    if q.package:
        details.append(P(f"Package: {q.package.name}"))
    if q.team:
        details.append(P(f"Team: {q.team}"))
    box = Table([[client, details]], colWidths=[width / 2 - 2 * mm, width / 2 - 2 * mm], spaceBefore=0)
    box.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), SOFT), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                             ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                             ("TOPPADDING", (0, 0), (-1, -1), 9), ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
                             ("LINEAFTER", (0, 0), (0, 0), .6, LINE)]))
    story += [box, Spacer(1, 7 * mm)]

    def grid(rows, widths, money_cols=()):
        t = Table(rows, colWidths=widths, repeatRows=1)
        style = [("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"), ("FONTSIZE", (0, 0), (-1, 0), 7.5),
                 ("TEXTCOLOR", (0, 0), (-1, 0), MUTE), ("LINEBELOW", (0, 0), (-1, 0), .8, INK),
                 ("LINEBELOW", (0, 1), (-1, -1), .4, LINE), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                 ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                 ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4)]
        for c in money_cols:
            style.append(("ALIGN", (c, 0), (c, -1), "RIGHT"))
        t.setStyle(TableStyle(style))
        return t

    # Events
    events = list(q.events.all())
    if events:
        rows = [["EVENT", "DATE", "TIME", "LOCATION", "TEAM"]]
        for e in events:
            rows.append([P(e.name, BOLD), [P(B.fmt_en(e.date) + " B.S.", BOLD), P(e.date.strftime("%a, %d %b %Y"), SMALL)], P(e.times or "-"),
                         P(e.location), P(e.team or q.team or "-", SMALL)])
        story += [P("Events covered", H2), grid(rows, [26 * mm, 36 * mm, 34 * mm, width - 132 * mm, 36 * mm]),
                  Spacer(1, 6 * mm)]

    # Package includes
    includes = q.include_list
    if includes:
        half = (len(includes) + 1) // 2
        cols = [[M(f"<font color='#a8865a'>•</font>&nbsp;&nbsp;{escape(x)}") for x in includes[:half]],
                [M(f"<font color='#a8865a'>•</font>&nbsp;&nbsp;{escape(x)}") for x in includes[half:]]]
        rows = [[cols[0][i] if i < len(cols[0]) else "", cols[1][i] if i < len(cols[1]) else ""] for i in range(half)]
        inc = Table(rows, colWidths=[width / 2, width / 2])
        inc.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 2),
                                 ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
        story += [KeepTogether([P("Package includes", H2), inc]), Spacer(1, 6 * mm)]

    # Prices
    rows = [["DESCRIPTION", "QTY", "RATE", "AMOUNT"]]
    for i in q.items.all():
        rows.append([P(i.description), str(i.quantity), "-" if i.complimentary else npr(i.rate),
                     M("<i>Complimentary</i>", ParagraphStyle("c", parent=RIGHT, textColor=GOLD)) if i.complimentary else npr(i.amount)])
    story += [P("Price", H2), grid(rows, [width - 86 * mm, 16 * mm, 34 * mm, 36 * mm], money_cols=(1, 2, 3))]

    totals = [["Subtotal", npr(q.subtotal)]]
    if q.discount:
        totals.append(["Discount", f"- {npr(q.discount)}"])
    totals += [["Total", npr(q.total)],
               [f"Advance to confirm ({q.advance_percent}%)", npr(q.advance_amount)],
               ["Balance after advance", npr(q.balance)]]
    t = Table(totals, colWidths=[52 * mm, 36 * mm], hAlign="RIGHT")
    total_row = 2 if q.discount else 1
    t.setStyle(TableStyle([
        ("ALIGN", (1, 0), (1, -1), "RIGHT"), ("TEXTCOLOR", (0, 0), (0, -1), MUTE), ("FONTSIZE", (0, 0), (-1, -1), 9.5),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("FONTNAME", (0, total_row), (-1, total_row), "Helvetica-Bold"), ("TEXTCOLOR", (0, total_row), (-1, total_row), INK),
        ("LINEABOVE", (0, total_row), (-1, total_row), .8, INK), ("FONTSIZE", (0, total_row), (-1, total_row), 11),
        ("BACKGROUND", (0, total_row + 1), (-1, total_row + 1), INK), ("TEXTCOLOR", (0, total_row + 1), (-1, total_row + 1), colors.white),
        ("FONTNAME", (0, total_row + 1), (-1, total_row + 1), "Helvetica-Bold"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ]))
    story += [Spacer(1, 3 * mm), KeepTogether(t), Spacer(1, 7 * mm)]

    # Delivery
    by = q.delivery_by
    line = f"<b>Full delivery within {q.delivery_days} days</b>"
    line += (f" of the last event, by <b>{B.fmt_en(by)} B.S.</b> ({by.strftime('%A, %d %B %Y')})." if by
             else " of the last event.")
    delivery = Table([[[P("DELIVERY", LABEL), Spacer(1, 3), Paragraph(line, BASE), P(q.delivery_note, SMALL)]]],
                     colWidths=[width])
    delivery.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), .8, GOLD), ("LEFTPADDING", (0, 0), (-1, -1), 10),
                                  ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 10)]))
    story += [KeepTogether(delivery), Spacer(1, 6 * mm)]

    # Notes and terms
    if q.term_list:
        story.append(KeepTogether([P("Notes & terms", H2)] + [
            M(f"<font color='#a8865a'>•</font>&nbsp;&nbsp;{escape(x)}") for x in q.term_list]))
        story.append(Spacer(1, 12 * mm))

    # Signatures and contact
    sign = Table([["", "", ""], [P("Client signature", SMALL), "", P(f"For {studio['name']}", SMALL)]],
                 colWidths=[60 * mm, width - 120 * mm, 60 * mm], rowHeights=[14 * mm, None])
    sign.setStyle(TableStyle([("LINEBELOW", (0, 0), (0, 0), .6, INK), ("LINEBELOW", (2, 0), (2, 0), .6, INK),
                              ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    story += [KeepTogether([sign, Spacer(1, 6 * mm),
                            P(f"Questions? Call or WhatsApp {studio['phone']}  ·  {studio['site']}",
                              ParagraphStyle("f", parent=SMALL, alignment=1))])]

    def page_footer(canvas, doc_):
        canvas.saveState()
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(MUTE)
        canvas.drawString(16 * mm, 9 * mm, f"{studio['name']}  ·  Quotation {q.number}")
        canvas.drawRightString(A4[0] - 16 * mm, 9 * mm, f"Page {doc_.page}")
        canvas.restoreState()

    doc.build(story, onFirstPage=page_footer, onLaterPages=page_footer)
    return buf.getvalue()
