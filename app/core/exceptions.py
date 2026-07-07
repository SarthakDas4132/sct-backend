<<<<<<< HEAD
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
=======
class DomainException(Exception):
    """Base class for all domain exceptions in Module 1."""
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)


class EntityNotFoundException(DomainException):
    """Raised when a requested entity (e.g., Supplier, ItemMaster) is not found."""
    pass


class DuplicateEntityException(DomainException):
    """Raised when attempting to create an entity with a duplicate code/SKU."""
    pass


class ProcurementValidationException(DomainException):
    """Raised when procurement data fails business logic validation."""
    pass


class AuthenticationException(DomainException):
    """Raised when authentication fails."""
>>>>>>> 8e92e3e1a77976101eee7ce21bf024e3038a07ea
    pass
