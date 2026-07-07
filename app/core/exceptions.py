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


# --- Module 1 / Auth exceptions ---

class DomainException(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


class EntityNotFoundException(DomainException):
    pass


class DuplicateEntityException(DomainException):
    pass


class ProcurementValidationException(DomainException):
    pass


class AuthenticationException(DomainException):
    pass
