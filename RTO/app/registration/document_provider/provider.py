import os
from abc import ABC, abstractmethod
from typing import Dict
from app.core.config import settings

class DocumentProvider(ABC):
    @abstractmethod
    def upload_document(
        self, 
        case_id: str, 
        document_category: str, 
        document_type: str, 
        file_content: bytes, 
        file_name: str
    ) -> str:
        """
        Uploads/stores a document and returns the unique storage path/URI.
        """
        pass

class ManualUploadProvider(DocumentProvider):
    def upload_document(
        self, 
        case_id: str, 
        document_category: str, 
        document_type: str, 
        file_content: bytes, 
        file_name: str
    ) -> str:
        # Create base upload directory
        case_dir = os.path.join(settings.upload_dir, "cases", case_id, document_category.lower())
        os.makedirs(case_dir, exist_ok=True)
        
        # Avoid file collision by cleaning document type name
        clean_doc_type = document_type.replace(" ", "_").lower()
        file_path = os.path.join(case_dir, f"{clean_doc_type}_{file_name}")
        
        # Write bytes
        with open(file_path, "wb") as f:
            f.write(file_content)
            
        return file_path

class DigiLockerProvider(DocumentProvider):
    def upload_document(
        self, 
        case_id: str, 
        document_category: str, 
        document_type: str, 
        file_content: bytes, 
        file_name: str
    ) -> str:
        raise NotImplementedError("DigiLocker provider integration is scheduled for Phase 2.")

class DocumentProviderRegistry:
    def __init__(self):
        self._providers: Dict[str, DocumentProvider] = {}
        
    def register(self, name: str, provider: DocumentProvider) -> None:
        self._providers[name] = provider
        
    def get(self, name: str) -> DocumentProvider:
        provider = self._providers.get(name.lower())
        if not provider:
            raise ValueError(f"Document provider '{name}' is not registered.")
        return provider

# Global Registry instance
provider_registry = DocumentProviderRegistry()

# Register default providers
provider_registry.register("manual", ManualUploadProvider())
provider_registry.register("digilocker", DigiLockerProvider())
