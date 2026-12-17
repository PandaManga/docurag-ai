import re

from pathlib import Path
from app.ingestion.models import Document

def extract_title(content: str, fallback: str) -> str:
    """Extract the first Markdown heading or use the filename."""
    for line in content.splitlines():
        if line.startswith("# "):
            title = line[2:].strip()
            # Remove MkDocs heading identifiers.
            title = re.sub(r"\s*\{\s*#[^}]+\}\s*$", "", title)
            return title.strip() or fallback

    return fallback

def load_documents(
    repo_root: Path,
    version: str,
    revision: str
) -> list[Document]:

    """Load FastAPI Markdown files into Document objects."""

    docs_dir = repo_root / "docs/en/docs"

    if not docs_dir.is_dir():
        raise FileNotFoundError(docs_dir)

    documents = []

    for file in sorted(docs_dir.rglob("*.md")):
        content = file.read_text(encoding="utf-8")
        # Store portable paths instead of machine-specific paths.
        path = file.relative_to(repo_root).as_posix()

        # Reference the exact revision used during ingestion.
        document = Document(
            source="fastapi",
            version=version,
            path=path,
            title=extract_title(content, file.stem),
            content=content,
            url=f"https://github.com/fastapi/fastapi/blob/{revision}/{path}"
        )

        documents.append(document)

    return documents
