import io
import logging
from app.services.ocr.base import BaseOCRProvider

logger = logging.getLogger(__name__)

class EasyOCRProvider(BaseOCRProvider):
    """
    EasyOCR concrete provider using PyTorch-based text detection.
    Lately initialized to avoid loading PyTorch into memory if not active.
    """

    def __init__(self):
        self._reader = None

    @property
    def reader(self):
        if self._reader is None:
            import easyocr
            logger.info("Initializing EasyOCR Reader model (English)...")
            self._reader = easyocr.Reader(['en'], gpu=False)
        return self._reader

    def extract_text(self, file_bytes: bytes, mime_type: str) -> str:
        # 1. Try to decode as plain text first (e.g. text/plain or mock text files)
        try:
            if mime_type == "text/plain" or (mime_type and "text" in mime_type):
                return file_bytes.decode("utf-8").strip()
        except Exception:
            pass

        # 2. Try to extract from PDF if it's a PDF file
        is_pdf = False
        if mime_type == "application/pdf" or file_bytes.startswith(b"%PDF"):
            is_pdf = True

        if is_pdf:
            try:
                import pypdf
                pdf_file = io.BytesIO(file_bytes)
                reader = pypdf.PdfReader(pdf_file)
                extracted_text = []
                for page in reader.pages:
                    text = page.extract_text()
                    if text:
                        extracted_text.append(text)
                full_text = "\n".join(extracted_text).strip()
                if full_text:
                    return full_text
            except Exception as e:
                logger.warning("pypdf extraction failed, falling back to OCR if possible: %s", str(e))

        # 3. Load bytes as image for EasyOCR
        from PIL import Image, ImageOps
        import numpy as np
        import re

        try:
            image = Image.open(io.BytesIO(file_bytes))
            # Auto-transpose EXIF orientation first
            image = ImageOps.exif_transpose(image)
            
            if image.mode != "RGB":
                image = image.convert("RGB")

            # Helper to run OCR on PIL image
            def run_ocr(img):
                img_np = np.array(img)
                results = self.reader.readtext(img_np)
                extracted_lines = []
                for (bbox, text, confidence) in results:
                    extracted_lines.append(text)
                return "\n".join(extracted_lines)

            # 1. Skip rotation checks if already in portrait orientation
            width, height = image.size
            if height >= width:
                return run_ocr(image)

            # Helper to count English words of length >= 4
            def get_score(txt):
                return len(re.findall(r"\b[a-zA-Z]{4,}\b", txt))

            # 2. For landscape images, use a smaller thumbnail copy to detect best orientation
            thumb_img = image.copy()
            thumb_img.thumbnail((500, 500))

            score_0 = get_score(run_ocr(thumb_img))
            
            # If original orientation is already highly readable, skip rotated thumbnail tests
            if score_0 >= 10:
                return run_ocr(image)

            # Test rotated thumbnails (extremely fast)
            thumb_90_cw = thumb_img.transpose(Image.ROTATE_270)
            score_90_cw = get_score(run_ocr(thumb_90_cw))

            thumb_90_ccw = thumb_img.transpose(Image.ROTATE_90)
            score_90_ccw = get_score(run_ocr(thumb_90_ccw))

            # Determine best rotation orientation
            best_rot = None
            best_score = score_0

            if score_90_cw > best_score:
                best_rot = Image.ROTATE_270
                best_score = score_90_cw
            if score_90_ccw > best_score:
                best_rot = Image.ROTATE_90
                best_score = score_90_ccw

            # Run full OCR only once on the selected best orientation
            if best_rot is not None:
                final_image = image.transpose(best_rot)
            else:
                final_image = image

            return run_ocr(final_image)
        except Exception as e:
            # Final fallback: try to decode as UTF-8 plain text in case mime_type was missing/wrong
            try:
                return file_bytes.decode("utf-8", errors="ignore").strip()
            except Exception:
                pass
            logger.error("EasyOCR text extraction failed: %s", str(e))
            raise RuntimeError(f"OCR engine failed to process image: {str(e)}") from e
