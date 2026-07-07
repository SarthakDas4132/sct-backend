import logging
from app.core.config import settings
from app.services.ocr.base import BaseOCRProvider
from app.services.ocr.mock_provider import MockOCRProvider

logger = logging.getLogger(__name__)

def get_ocr_provider() -> BaseOCRProvider:
    """
    Factory function to return the configured OCR provider.
    Supports easyocr, gemini-multimodal, gemini-text, and mock.
    Gracefully falls back if Gemini keys are missing.
    """
    provider_name = settings.OCR_PROVIDER.lower().strip()
    
    if provider_name in ("gemini-multimodal", "gemini-text"):
        if not settings.GEMINI_API_KEY:
            logger.warning(
                f"OCR_PROVIDER is set to '{provider_name}' but GEMINI_API_KEY is missing. "
                f"Falling back to easyocr provider."
            )
            provider_name = "easyocr"
        else:
            try:
                from app.services.ocr.gemini_provider import GeminiMultimodalProvider, GeminiTextProvider
                if provider_name == "gemini-multimodal":
                    return GeminiMultimodalProvider()
                else:
                    return GeminiTextProvider()
            except Exception as e:
                logger.error(f"Failed to initialize Gemini provider: {str(e)}. Falling back to easyocr.")
                provider_name = "easyocr"

    if provider_name == "easyocr":
        try:
            from app.services.ocr.easyocr_provider import EasyOCRProvider
            return EasyOCRProvider()
        except ImportError:
            logger.warning("easyocr not installed. Falling back to MockOCRProvider.")
            return MockOCRProvider()

    return MockOCRProvider()

