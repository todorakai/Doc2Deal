"""Document data models."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class DocumentCreate(BaseModel):
    """Model for creating a document record."""
    filename: str
    file_size: int
    mime_type: str = "application/pdf"
    storage_path: Optional[str] = None
    raw_text: Optional[str] = None


class Document(BaseModel):
    """Full document model."""
    id: str
    filename: str
    file_size: int
    mime_type: str
    storage_path: Optional[str] = None
    raw_text: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class ParsedDocument(BaseModel):
    """Result of parsing a PDF document."""
    text: str
    page_count: int
    metadata: dict = {}
    
    @property
    def is_empty(self) -> bool:
        """Check if document has no extractable text."""
        return not self.text or not self.text.strip()
