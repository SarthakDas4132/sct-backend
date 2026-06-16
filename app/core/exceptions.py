class InventoryError(Exception):
    """Base class for application-specific failures."""


class NotFoundError(InventoryError):
    pass


class ValidationError(InventoryError):
    pass


class InsufficientStockError(InventoryError):
    pass

