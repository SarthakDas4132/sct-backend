from app.services.ocr.base import BaseOCRProvider

class MockOCRProvider(BaseOCRProvider):
    """
    Mock OCR Provider for testing and local environments without machine learning setup.
    Detects keywords or returns a standard mock text block mimicking an invoice.
    """

    def extract_text(self, file_bytes: bytes, mime_type: str) -> str:
        # Simple heuristic: if bytes contain a test string or just return standard invoice layout
        # Let's decode if it's text, otherwise return mock invoice text.
        try:
            decoded = file_bytes.decode("utf-8", errors="ignore").strip()
            if "Brake Pad" in decoded or "Engine Oil" in decoded:
                return decoded
        except Exception:
            pass

        return """
        INVOICE #INV-99882
        Date: 2026-07-01
        ------------------------------
        Item Description     Qty   Price
        ------------------------------
        Brake Pad            20    $40.00
        Engine Oil           15    $15.00
        ------------------------------
        Total Amount: $1025.00
        """
