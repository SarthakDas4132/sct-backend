from io import BytesIO
import logging

from app.core.exceptions import QRCodeGenerationError


logger = logging.getLogger(__name__)


def generate_qr_png(payload: str) -> BytesIO:
    if not payload or not payload.strip():
        logger.error("Cannot generate QR code with an empty payload.")
        raise QRCodeGenerationError("QR code payload cannot be empty.")

    try:
        import qrcode

        qr_code = qrcode.QRCode(
            version=None,
            error_correction=qrcode.constants.ERROR_CORRECT_M,
            box_size=8,
            border=2,
        )
        qr_code.add_data(payload)
        qr_code.make(fit=True)

        image = qr_code.make_image(fill_color="black", back_color="white")
        buffer = BytesIO()
        image.save(buffer, format="PNG")
        buffer.seek(0)

        if buffer.getbuffer().nbytes == 0:
            logger.error("QR code generation produced an empty PNG buffer.")
            raise QRCodeGenerationError("QR code image could not be created.")

        logger.debug("Generated QR PNG successfully. Payload length: %s", len(payload))
        return buffer
    except QRCodeGenerationError:
        raise
    except Exception as exc:
        logger.exception("Failed to generate QR code PNG.")
        raise QRCodeGenerationError("Failed to generate QR code image.") from exc
