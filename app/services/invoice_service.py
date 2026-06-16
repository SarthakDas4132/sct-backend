from io import BytesIO
from decimal import Decimal

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.models.bill import Bill


class InvoiceService:
    @staticmethod
    def generate_invoice_pdf(bill: Bill) -> BytesIO:
        buffer = BytesIO()
        document = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=18 * mm,
            leftMargin=18 * mm,
            topMargin=18 * mm,
            bottomMargin=18 * mm,
        )

        styles = getSampleStyleSheet()
        story = []
        story.append(Paragraph("Invoice", styles["Title"]))
        story.append(Spacer(1, 6))
        story.append(Paragraph(f"Bill Number: {bill.bill_number}", styles["Normal"]))
        story.append(Paragraph(f"Customer: {bill.customer_name or 'Walk-in Customer'}", styles["Normal"]))
        story.append(Paragraph(f"Date: {bill.created_at:%Y-%m-%d %H:%M:%S}", styles["Normal"]))
        story.append(Spacer(1, 12))

        table_data = [["Product", "Qty", "Rate", "Amount"]]
        for item in bill.items:
            table_data.append(
                [
                    item.product_name,
                    str(item.quantity),
                    f"{Decimal(str(item.rate)):.2f}",
                    f"{Decimal(str(item.amount)):.2f}",
                ]
            )
        table_data.append(["", "", "Total", f"{Decimal(str(bill.total_amount)):.2f}"])

        table = Table(table_data, colWidths=[80 * mm, 20 * mm, 30 * mm, 30 * mm])
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f2937")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#d1d5db")),
                    ("BACKGROUND", (0, 1), (-1, -2), colors.whitesmoke),
                    ("BACKGROUND", (2, -1), (-1, -1), colors.HexColor("#e5e7eb")),
                    ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
                    ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
                    ("TOPPADDING", (0, 0), (-1, 0), 8),
                ]
            )
        )
        story.append(table)
        document.build(story)
        buffer.seek(0)
        return buffer

