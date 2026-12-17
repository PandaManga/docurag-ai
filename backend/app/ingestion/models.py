from dataclasses import dataclass


@dataclass
class Document:
    """Represent a source document and its metadata."""
    source: str
    version: str
    path: str
    title: str
    content: str
    url: str