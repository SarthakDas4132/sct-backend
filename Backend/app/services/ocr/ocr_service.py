import logging
from app.schemas.ocr import OCRExtractResponse
from app.services.ocr.factory import get_ocr_provider
from app.services.ocr.parser import ocr_parser

logger = logging.getLogger(__name__)


class OCRService:
    """
    Orchestrates the OCR pipeline:
    1. Pass invoice file bytes to the OCR provider -> extract raw text.
    2. Pass raw text to parser -> build list of item_name + quantity.
    3. Return structured payload.
    OCRService NEVER directly writes to the database.
    """

    def __init__(self):
        self._provider = None

    @property
    def provider(self):
        if self._provider is None:
            self._provider = get_ocr_provider()
        return self._provider

    def extract(self, file_bytes: bytes, mime_type: str) -> OCRExtractResponse:
        logger.info("Starting OCR extraction for file of type %s", mime_type)

        # 1. OCR text extraction
        raw_text = self.provider.extract_text(file_bytes, mime_type)

        # 2. Text parsing to structured items
        items = ocr_parser.parse_raw_text(raw_text)

        logger.info("OCR parsed %d structured items", len(items))

        # 3. Build response payload (ready for UI preview and correction)
        return OCRExtractResponse(
            raw_text=raw_text,
            items=items,
            confidence_note=(
                "OCR extraction complete. Please verify, add missing items, "
                "or correct quantities before saving."
            )
        )


ocr_service = OCRService()
