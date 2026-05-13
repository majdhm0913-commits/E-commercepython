"""Génération de facture PDF (ReportLab), sans API externe."""
from io import BytesIO
from xml.sax.saxutils import escape

from django.utils import timezone
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def _fmt_datetime(order):
    dt = timezone.localtime(order.created_at)
    return dt.strftime("%d/%m/%Y %H:%M")


def build_order_invoice_pdf(order) -> bytes:
    buf = BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
    )
    styles = getSampleStyleSheet()
    story = [
        Paragraph("<b>Artima</b> — Facture", styles["Title"]),
        Spacer(1, 0.6 * cm),
        Paragraph(f"<b>Commande n°</b> {order.id}", styles["Heading2"]),
        Paragraph(f"<b>Date :</b> {_fmt_datetime(order)}", styles["Normal"]),
        Spacer(1, 0.3 * cm),
    ]
    if order.user_id:
        story.append(
            Paragraph(
                f"<b>Client :</b> {escape(order.user.get_username())}",
                styles["Normal"],
            )
        )
    story.append(
        Paragraph(
            f"<b>Adresse de livraison :</b> {escape(order.shipping_address)}",
            styles["Normal"],
        )
    )
    story.append(Spacer(1, 0.7 * cm))

    data = [["Produit", "Prix unit. (MAD)", "Qté", "Sous-total (MAD)"]]
    for line in order.items.all():
        if not line.product:
            continue
        name = escape(line.product.name)
        unit = str(line.price or 0)
        qty = str(line.quantity)
        subtotal = (line.price or 0) * line.quantity
        data.append([name, unit, qty, str(subtotal)])

    data.append(["", "", "Total", str(order.total)])

    table = Table(data, colWidths=[7 * cm, 3.5 * cm, 2 * cm, 3.5 * cm])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 10),
                ("GRID", (0, 0), (-1, -2), 0.5, colors.grey),
                ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
                ("ALIGN", (0, 1), (0, -2), "LEFT"),
                ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
                ("LINEABOVE", (0, -1), (-1, -1), 1, colors.black),
            ]
        )
    )
    story.append(table)
    doc.build(story)
    return buf.getvalue()
