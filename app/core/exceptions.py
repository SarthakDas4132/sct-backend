class InventoryError(Exception):
    """Base class for application-specific failures."""


class NotFoundError(InventoryError):
    pass


class ValidationError(InventoryError):
    pass


class InsufficientStockError(InventoryError):
    pass


class QRCodeGenerationError(InventoryError):
    pass


class InvoiceGenerationError(InventoryError):
    pass
