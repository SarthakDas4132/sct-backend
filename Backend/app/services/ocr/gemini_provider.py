import base64
import logging
import json
import httpx
from app.core.config import settings
from app.services.ocr.base import BaseOCRProvider
from app.services.ocr.easyocr_provider import EasyOCRProvider

logger = logging.getLogger(__name__)

GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent"

class GeminiMultimodalProvider(BaseOCRProvider):
    """
    Direct multimodal extraction via Google Gemini 1.5 Flash REST API.
    Sends the PDF/Image bytes directly to Gemini.
    """
    def extract_text(self, file_bytes: bytes, mime_type: str) -> str:
        api_key = settings.GEMINI_API_KEY
        if not api_key:
            raise ValueError("GEMINI_API_KEY is not set in environment or .env file.")

        # Fallback to application/pdf or octet-stream if mime_type is missing
        resolved_mime = mime_type or "application/pdf"
        # If it looks like plain text or has no format, send as text if possible, but multimodal is best with images/pdfs
        if not resolved_mime or resolved_mime == "text/plain":
            resolved_mime = "application/pdf" # Default to pdf or image

        # Encode file bytes to base64
        base64_data = base64.b64encode(file_bytes).decode("utf-8")
        
        # Prepare payload
        payload = {
            "contents": [
                {
                    "parts": [
                        {
                            "text": (
                                "Extract all the items and their quantities received from the attached invoice/document. "
                                "Only include actual goods/items that are procured. "
                                "Ignore tax calculations (CGST, SGST, IGST, VAT), totals, sub-totals, consignee/buyer/seller addresses, "
                                "dates, terms of delivery, bank details, and other metadata. "
                                "Provide the output strictly as JSON matching the requested schema."
                            )
                        },
                        {
                            "inlineData": {
                                "mimeType": resolved_mime,
                                "data": base64_data
                            }
                        }
                    ]
                }
            ],
            "generationConfig": {
                "responseMimeType": "application/json",
                "responseSchema": {
                    "type": "OBJECT",
                    "properties": {
                        "items": {
                            "type": "ARRAY",
                            "items": {
                                "type": "OBJECT",
                                "properties": {
                                    "item_name": { "type": "STRING" },
                                    "quantity_received": { "type": "INTEGER" }
                                },
                                "required": ["item_name", "quantity_received"]
                            }
                        }
                    },
                    "required": ["items"]
                }
            }
        }

        url = f"{GEMINI_API_URL}?key={api_key}"
        logger.info("Sending multimodal request to Gemini API...")
        try:
            response = httpx.post(url, json=payload, timeout=30.0)
            response.raise_for_status()
            result = response.json()
            
            # Extract text response from Gemini structure
            candidates = result.get("candidates", [])
            if candidates:
                parts = candidates[0].get("content", {}).get("parts", [])
                if parts:
                    text_out = parts[0].get("text", "").strip()
                    logger.info("Gemini multimodal extraction successful.")
                    return text_out
            
            raise RuntimeError(f"Unexpected response structure from Gemini API: {result}")
        except httpx.HTTPStatusError as e:
            logger.error("Gemini API call failed: %s %s", e.response.status_code, e.response.text)
            raise RuntimeError(f"Gemini API returned status {e.response.status_code}: {e.response.text}") from e
        except Exception as e:
            logger.error("Gemini API request failed: %s", str(e))
            raise RuntimeError(f"Failed to communicate with Gemini API: {str(e)}") from e


class GeminiTextProvider(BaseOCRProvider):
    """
    Extracts text locally first (using EasyOCR/PyPDF) then uses Gemini API
    to parse that text into structured JSON.
    """
    def __init__(self):
        # Fall back to EasyOCR for local OCR step
        self.local_provider = EasyOCRProvider()

    def extract_text(self, file_bytes: bytes, mime_type: str) -> str:
        api_key = settings.GEMINI_API_KEY
        if not api_key:
            raise ValueError("GEMINI_API_KEY is not set in environment or .env file.")

        # Step 1: Extract raw text locally
        logger.info("Running local text extraction...")
        raw_text = self.local_provider.extract_text(file_bytes, mime_type)
        if not raw_text:
            return json.dumps({"items": []})

        # Step 2: Use Gemini to parse the extracted raw text
        payload = {
            "contents": [
                {
                    "parts": [
                        {
                            "text": (
                                f"Extract the purchased/procured items and their quantities from the following raw invoice text.\n"
                                f"Only include actual goods/items that are procured. "
                                f"Ignore tax calculations (CGST, SGST, IGST, VAT), totals, sub-totals, consignee/buyer/seller addresses, "
                                f"dates, terms of delivery, bank details, and other metadata.\n\n"
                                f"Raw text:\n{raw_text}"
                            )
                        }
                    ]
                }
            ],
            "generationConfig": {
                "responseMimeType": "application/json",
                "responseSchema": {
                    "type": "OBJECT",
                    "properties": {
                        "items": {
                            "type": "ARRAY",
                            "items": {
                                "type": "OBJECT",
                                "properties": {
                                    "item_name": { "type": "STRING" },
                                    "quantity_received": { "type": "INTEGER" }
                                },
                                "required": ["item_name", "quantity_received"]
                            }
                        }
                    },
                    "required": ["items"]
                }
            }
        }

        url = f"{GEMINI_API_URL}?key={api_key}"
        logger.info("Sending text parsing request to Gemini API...")
        try:
            response = httpx.post(url, json=payload, timeout=30.0)
            response.raise_for_status()
            result = response.json()
            
            candidates = result.get("candidates", [])
            if candidates:
                parts = candidates[0].get("content", {}).get("parts", [])
                if parts:
                    text_out = parts[0].get("text", "").strip()
                    logger.info("Gemini text parsing successful.")
                    return text_out
            
            raise RuntimeError(f"Unexpected response structure from Gemini API: {result}")
        except httpx.HTTPStatusError as e:
            logger.error("Gemini API call failed: %s %s", e.response.status_code, e.response.text)
            raise RuntimeError(f"Gemini API returned status {e.response.status_code}: {e.response.text}") from e
        except Exception as e:
            logger.error("Gemini API request failed: %s", str(e))
            raise RuntimeError(f"Failed to communicate with Gemini API: {str(e)}") from e
