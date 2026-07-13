from app.registration.document_provider.provider import (
    DocumentProvider,
    ManualUploadProvider,
    DigiLockerProvider,
    provider_registry,
)

__all__ = [
    "DocumentProvider",
    "ManualUploadProvider",
    "DigiLockerProvider",
    "provider_registry",
]
