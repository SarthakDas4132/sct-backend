import abc

class BaseOCRProvider(abc.ABC):
    """
    Abstract interface for OCR engines.
    Allows easy swapping between EasyOCR, Tesseract, PaddleOCR, or cloud services.
    """

    @abc.abstractmethod
    def extract_text(self, file_bytes: bytes, mime_type: str) -> str:
        """
        Extracts raw text from an image or PDF document.

        Args:
            file_bytes: Raw binary content of the invoice/document.
            mime_type: File content type (e.g. image/png, application/pdf).

        Returns:
            str: Extracted raw text.
        """
        pass
