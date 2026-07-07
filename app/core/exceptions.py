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
    pass
