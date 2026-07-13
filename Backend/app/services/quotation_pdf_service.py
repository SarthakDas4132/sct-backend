from decimal import Decimal
from io import BytesIO
import logging

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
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

            # Custom paragraph styles for header layout
            company_title_style = ParagraphStyle(
                "CompanyTitle",
                parent=styles["Normal"],
                fontName="Helvetica-Bold",
                fontSize=16,
                leading=20,
                textColor=colors.HexColor("#0f172a")
            )
            
            doc_type_style = ParagraphStyle(
                "DocType",
                parent=styles["Normal"],
                fontName="Helvetica-Bold",
                fontSize=20,
                leading=24,
                textColor=colors.HexColor("#0f172a"),
                alignment=2  # Right-aligned
            )
            
            right_align_style = ParagraphStyle(
                "RightAlign",
                parent=styles["Normal"],
                alignment=2  # Right-aligned
            )

            # Header Table (Company Details & Document Title)
            header_data = [
                [
                    Paragraph(f"<b>{settings.company_name}</b>", company_title_style),
                    Paragraph("QUOTATION", doc_type_style)
                ],
                [
                    Paragraph(f"{settings.company_address}<br/>Phone: {settings.company_phone} | Email: {settings.company_email}", styles["Normal"]),
                    Paragraph(f"Quotation No: {quotation.quotation_number}<br/>Date: {quotation.created_at:%Y-%m-%d %H:%M:%S}<br/>Status: <b>{quotation.status}</b>", right_align_style)
                ]
            ]
            header_table = Table(header_data, colWidths=[110 * mm, 64 * mm])
            header_table.setStyle(TableStyle([
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ]))
            story.append(header_table)
            story.append(Spacer(1, 6))

            # Thin Divider Line
            divider = Table([[""]], colWidths=[174 * mm], rowHeights=[1])
            divider.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#cbd5e1")),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ]))
            story.append(divider)
            story.append(Spacer(1, 8))

            # Metadata Table (Customer Details & Sales details)
            meta_data = [
                [
                    Paragraph("<b>Customer Details:</b>", styles["Heading3"] if "Heading3" in styles else styles["Heading2"]),
                    Paragraph("<b>Vehicle / Sales Details:</b>", styles["Heading3"] if "Heading3" in styles else styles["Heading2"]),
                ],
                [
                    Paragraph(f"Name: {quotation.customer_name}<br/>Mobile: {quotation.customer_mobile}<br/>Address: {quotation.customer_address or 'N/A'}", styles["Normal"]),
                    Paragraph(f"Model Name: <b>{quotation.model_name or 'N/A'}</b><br/>Advisor: {quotation.customer_advisor or 'N/A'}<br/>Advisor Mobile: {quotation.advisor_mobile or 'N/A'}", styles["Normal"]),
                ]
            ]
            meta_table = Table(meta_data, colWidths=[87 * mm, 87 * mm])
            meta_table.setStyle(TableStyle([
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 2),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ]))
            story.append(meta_table)
            story.append(Spacer(1, 10))

            # Table Heading
            story.append(Paragraph("Pricing & Charge Details", styles["Heading2"]))
            story.append(Spacer(1, 4))

            # Pricing Table Construction
            table_data = [["Product / Description", "Qty", "Rate (Rs.)", "Amount (Rs.)"]]
            for item in quotation.items:
                table_data.append(
                    [
                        item.product_name,
                        str(item.quantity),
                        f"{Decimal(str(item.rate)):.2f}",
                        f"{Decimal(str(item.amount)):.2f}",
                    ]
                )
            
            num_items = len(quotation.items)
            items_total = sum(Decimal(str(item.amount)) for item in quotation.items)
            
            summary_start_row = num_items + 1
            
            # Subtotal (Ex-showroom price) row
            table_data.append(["Ex-Showroom Price", "", "", f"{items_total:.2f}"])
            
            # Commercial charges
            charges = [
                ("Insurance", quotation.insurance),
                ("RTO", quotation.rto),
                ("TCS", quotation.tcs),
                ("Fast Tag", quotation.fast_tag),
                ("Extended Warranty", quotation.extended_warranty),
                ("Accessories", quotation.accessories),
                ("Value Added Services (VAS)", quotation.vas),
            ]
            
            for label, val in charges:
                val_dec = Decimal(str(val or 0))
                if val_dec > 0:
                    table_data.append([label, "", "", f"{val_dec:.2f}"])
            
            # Grand Total row
            table_data.append(["Grand Total (On-Road Price)", "", "", f"{Decimal(str(quotation.total_amount)):.2f}"])
            
            # Build TableStyle dynamically
            total_rows = len(table_data)
            table_style_commands = [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f172a")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 6),
                ("TOPPADDING", (0, 0), (-1, 0), 6),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#d1d5db")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ALIGN", (0, 0), (0, -1), "LEFT"),
                ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
            ]
            
            # Alternating background colors for item rows
            for r in range(1, num_items + 1):
                bg_color = colors.HexColor("#f8fafc") if r % 2 == 1 else colors.white
                table_style_commands.append(("BACKGROUND", (0, r), (-1, r), bg_color))
            
            # Format and Span the summary rows
            for r in range(summary_start_row, total_rows):
                table_style_commands.append(("SPAN", (0, r), (2, r)))
                table_style_commands.append(("FONTNAME", (0, r), (-1, r), "Helvetica-Bold"))
                
                # Highlight Grand Total differently
                if r == total_rows - 1:
                    table_style_commands.append(("BACKGROUND", (0, r), (-1, r), colors.HexColor("#cbd5e1")))
                    table_style_commands.append(("BOTTOMPADDING", (0, r), (-1, r), 8))
                    table_style_commands.append(("TOPPADDING", (0, r), (-1, r), 8))
                else:
                    table_style_commands.append(("BACKGROUND", (0, r), (-1, r), colors.HexColor("#f1f5f9")))
                    table_style_commands.append(("BOTTOMPADDING", (0, r), (-1, r), 5))
                    table_style_commands.append(("TOPPADDING", (0, r), (-1, r), 5))
                    
            table = Table(table_data, colWidths=[85 * mm, 20 * mm, 35 * mm, 35 * mm])
            table.setStyle(TableStyle(table_style_commands))
            story.append(table)

            if quotation.notes:
                story.append(Spacer(1, 10))
                story.append(Paragraph("Notes", styles["Heading2"]))
                story.append(Paragraph(quotation.notes, styles["Normal"]))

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
