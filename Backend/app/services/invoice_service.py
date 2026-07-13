from decimal import Decimal
from io import BytesIO
import logging

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.core.config import settings
from app.core.exceptions import InvoiceGenerationError, QRCodeGenerationError
from app.models.bill import Bill
from app.utils.qr import generate_qr_png


logger = logging.getLogger(__name__)


class InvoiceService:
    @staticmethod
    def _build_qr_payload(bill: Bill) -> str:
        bill_number = str(bill.bill_number)
        if bill.customer_id is None:
            return f"inventory-billing://invoice?bill_id={bill.id}&bill_number={bill_number}"
        return (
            "inventory-billing://customer-profile"
            f"?customer_id={bill.customer_id}&bill_id={bill.id}&bill_number={bill_number}"
        )

    @staticmethod
    def _draw_qr(canvas, doc, qr_buffer: BytesIO) -> None:
        page_width, _ = doc.pagesize
        qr_size = 32 * mm
        x_position = page_width - doc.rightMargin - qr_size
        y_position = 12 * mm

        if x_position < 0 or y_position < 0:
            logger.error(
                "QR position is outside page bounds. x=%s, y=%s, size=%s",
                x_position,
                y_position,
                qr_size,
            )
            raise InvoiceGenerationError("QR code position is outside the invoice page.")

        qr_buffer.seek(0)
        canvas.drawImage(
            ImageReader(qr_buffer),
            x_position,
            y_position,
            width=qr_size,
            height=qr_size,
            preserveAspectRatio=True,
            mask="auto",
        )
        canvas.setFont("Helvetica", 7)
        canvas.drawRightString(page_width - doc.rightMargin, y_position - 4 * mm, "Scan with Inventory Billing app")

    @staticmethod
    def generate_invoice_pdf(bill: Bill) -> BytesIO:
        try:
            qr_payload = InvoiceService._build_qr_payload(bill)
            qr_buffer = generate_qr_png(qr_payload)
            logger.info(
                "Generated invoice QR for bill_id=%s customer_id=%s payload=%s",
                bill.id,
                bill.customer_id,
                qr_payload,
            )

            buffer = BytesIO()
            doc = SimpleDocTemplate(
                buffer,
                pagesize=A4,
                rightMargin=18 * mm,
                leftMargin=18 * mm,
                topMargin=18 * mm,
                bottomMargin=50 * mm,
            )

            styles = getSampleStyleSheet()
            story = []

            story.append(Paragraph(settings.company_name, styles["Title"]))
            story.append(Paragraph(settings.company_address, styles["Normal"]))
            story.append(Paragraph(f"Phone: {settings.company_phone} | Email: {settings.company_email}", styles["Normal"]))
            story.append(Spacer(1, 8))
            story.append(Paragraph("Tax Invoice", styles["Heading1"]))
            story.append(Paragraph(f"Bill No: {bill.bill_number}", styles["Normal"]))
            story.append(Paragraph(f"Date: {bill.created_at:%Y-%m-%d %H:%M:%S}", styles["Normal"]))

            if bill.customer_name:
                story.append(Spacer(1, 6))
                story.append(Paragraph("Customer", styles["Heading2"]))
                story.append(Paragraph(f"Name: {bill.customer_name}", styles["Normal"]))

            story.append(Spacer(1, 6))
            story.append(Paragraph("Payment Details", styles["Heading2"]))
            story.append(Paragraph(f"Method: {bill.payment_method}", styles["Normal"]))
            story.append(Paragraph(f"Status: {bill.payment_status}", styles["Normal"]))
            if bill.payment_reference:
                story.append(Paragraph(f"Reference: {bill.payment_reference}", styles["Normal"]))
            if bill.finance_reference:
                story.append(Paragraph(f"Finance Reference: {bill.finance_reference}", styles["Normal"]))
            if bill.finance_company_name:
                story.append(Paragraph(f"Finance Company: {bill.finance_company_name}", styles["Normal"]))
            if Decimal(str(bill.advance_payment or 0)) > 0:
                story.append(Paragraph(f"Advance Payment: Rs. {Decimal(str(bill.advance_payment)):.2f}", styles["Normal"]))
            if Decimal(str(bill.down_payment or 0)) > 0:
                story.append(Paragraph(f"Down Payment: Rs. {Decimal(str(bill.down_payment)):.2f}", styles["Normal"]))
            if Decimal(str(bill.loan_amount or 0)) > 0:
                story.append(Paragraph(f"Loan Amount: Rs. {Decimal(str(bill.loan_amount)):.2f}", styles["Normal"]))
            if Decimal(str(bill.paid_amount or 0)) > 0:
                story.append(Paragraph(f"Received Now: Rs. {Decimal(str(bill.paid_amount)):.2f}", styles["Normal"]))
            if Decimal(str(bill.balance_amount or 0)) > 0:
                story.append(Paragraph(f"Balance: Rs. {Decimal(str(bill.balance_amount)):.2f}", styles["Normal"]))
            if bill.emi_detail is not None:
                story.append(
                    Paragraph(
                        f"EMI: {bill.emi_detail.tenure_months} months x Rs. {Decimal(str(bill.emi_detail.emi_amount)):.2f}",
                        styles["Normal"],
                    )
                )

            story.append(Spacer(1, 12))

            table_data = [["Product", "Qty", "Rate (Rs.)", "Amount (Rs.)"]]
            for item in bill.items:
                table_data.append([
                    item.product_name,
                    str(item.quantity),
                    f"{Decimal(str(item.rate)):.2f}",
                    f"{Decimal(str(item.amount)):.2f}",
                ])
            table_data.append(["", "", "Total", f"{Decimal(str(bill.total_amount)):.2f}"])

            table = Table(table_data, colWidths=[85 * mm, 20 * mm, 35 * mm, 35 * mm])
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f2937")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
                ("TOPPADDING", (0, 0), (-1, 0), 8),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#d1d5db")),
                ("BACKGROUND", (0, 1), (-1, -2), colors.whitesmoke),
                ("BACKGROUND", (2, -1), (-1, -1), colors.HexColor("#e5e7eb")),
                ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
                ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]))
            story.append(table)

            doc.build(story, onFirstPage=lambda canvas, doc: InvoiceService._draw_qr(canvas, doc, qr_buffer))
            buffer.seek(0)

            if buffer.getbuffer().nbytes == 0:
                logger.error("Invoice PDF generation produced an empty buffer for bill_id=%s.", bill.id)
                raise InvoiceGenerationError("Invoice PDF could not be created.")

            logger.info("Generated invoice PDF for bill_id=%s.", bill.id)
            return buffer
        except (InvoiceGenerationError, QRCodeGenerationError):
            raise
        except Exception as exc:
            logger.exception("Failed to generate invoice PDF for bill_id=%s.", getattr(bill, "id", None))
            raise InvoiceGenerationError("Failed to generate invoice PDF.") from exc
