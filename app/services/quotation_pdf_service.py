from decimal import Decimal
from io import BytesIO
import logging

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.core.config import settings
from app.core.exceptions import InvoiceGenerationError
from app.models.quotation import Quotation


logger = logging.getLogger(__name__)


class QuotationPDFService:
    @staticmethod
    def generate_quotation_pdf(quotation: Quotation) -> BytesIO:
        try:
            buffer = BytesIO()
            doc = SimpleDocTemplate(
                buffer,
                pagesize=A4,
                rightMargin=18 * mm,
                leftMargin=18 * mm,
                topMargin=18 * mm,
                bottomMargin=18 * mm,
            )

            styles = getSampleStyleSheet()
            story = []

            story.append(Paragraph(settings.company_name, styles["Title"]))
            story.append(Paragraph(settings.company_address, styles["Normal"]))
            story.append(
                Paragraph(
                    f"Phone: {settings.company_phone} | Email: {settings.company_email}",
                    styles["Normal"],
                )
            )
            story.append(Spacer(1, 10))
            story.append(Paragraph("Quotation", styles["Heading1"]))
            story.append(Paragraph(f"Quotation No: {quotation.quotation_number}", styles["Normal"]))
            story.append(Paragraph(f"Status: {quotation.status}", styles["Normal"]))
            story.append(Paragraph(f"Date: {quotation.created_at:%Y-%m-%d %H:%M:%S}", styles["Normal"]))

            story.append(Spacer(1, 8))
            story.append(Paragraph("Customer", styles["Heading2"]))
            story.append(Paragraph(f"Name: {quotation.customer_name}", styles["Normal"]))
            story.append(Paragraph(f"Mobile: {quotation.customer_mobile}", styles["Normal"]))
            if quotation.customer_address:
                story.append(Paragraph(f"Address: {quotation.customer_address}", styles["Normal"]))
            story.append(Paragraph(f"Model Name: {quotation.model_name}", styles["Normal"]))
            story.append(Paragraph(f"Customer Advisor: {quotation.customer_advisor}", styles["Normal"]))
            story.append(Paragraph(f"Advisor Mobile: {quotation.advisor_mobile}", styles["Normal"]))

            story.append(Spacer(1, 8))
            story.append(Paragraph("Quotation Breakdown", styles["Heading2"]))
            story.append(Paragraph(f"Invoice Value: {Decimal(str(quotation.invoice_value)):.2f}", styles["Normal"]))
            story.append(Paragraph(f"Insurance: {Decimal(str(quotation.insurance)):.2f}", styles["Normal"]))
            story.append(Paragraph(f"RTO: {Decimal(str(quotation.rto)):.2f}", styles["Normal"]))
            story.append(Paragraph(f"TCS: {Decimal(str(quotation.tcs)):.2f}", styles["Normal"]))
            story.append(Paragraph(f"Fast Tag: {Decimal(str(quotation.fast_tag)):.2f}", styles["Normal"]))
            story.append(Paragraph(f"Extended Warranty: {Decimal(str(quotation.extended_warranty)):.2f}", styles["Normal"]))
            story.append(Paragraph(f"Accessories: {Decimal(str(quotation.accessories)):.2f}", styles["Normal"]))
            story.append(Paragraph(f"VAS: {Decimal(str(quotation.vas)):.2f}", styles["Normal"]))

            if quotation.notes:
                story.append(Spacer(1, 8))
                story.append(Paragraph("Notes", styles["Heading2"]))
                story.append(Paragraph(quotation.notes, styles["Normal"]))

            story.append(Spacer(1, 12))

            table_data = [["Product", "Qty", "Rate (Rs.)", "Amount (Rs.)"]]
            for item in quotation.items:
                table_data.append(
                    [
                        item.product_name,
                        str(item.quantity),
                        f"{Decimal(str(item.rate)):.2f}",
                        f"{Decimal(str(item.amount)):.2f}",
                    ]
                )
            table_data.append(["", "", "Total", f"{Decimal(str(quotation.total_amount)):.2f}"])

            table = Table(table_data, colWidths=[85 * mm, 20 * mm, 35 * mm, 35 * mm])
            table.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f172a")),
                        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                        ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
                        ("TOPPADDING", (0, 0), (-1, 0), 8),
                        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#d1d5db")),
                        ("BACKGROUND", (0, 1), (-1, -2), colors.HexColor("#f8fafc")),
                        ("BACKGROUND", (2, -1), (-1, -1), colors.HexColor("#e2e8f0")),
                        ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
                        ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
                        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ]
                )
            )
            story.append(table)

            if quotation.rejection_reason:
                story.append(Spacer(1, 10))
                story.append(Paragraph("Rejection Reason", styles["Heading2"]))
                story.append(Paragraph(quotation.rejection_reason, styles["Normal"]))

            doc.build(story)
            buffer.seek(0)
            if buffer.getbuffer().nbytes == 0:
                raise InvoiceGenerationError("Quotation PDF could not be created.")
            return buffer
        except InvoiceGenerationError:
            raise
        except Exception as exc:
            logger.exception(
                "Failed to generate quotation PDF for quotation_id=%s.",
                getattr(quotation, "id", None),
            )
            raise InvoiceGenerationError("Failed to generate quotation PDF.") from exc
