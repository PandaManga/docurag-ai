import json
from dataclasses import asdict
from pathlib import Path

from app.ingestion.models import Document


def save_documents(
    documents: list[Document],
    output_path: Path
) -> None:
    """Save processed documents as JSON Lines."""

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        for document in documents:
            record = asdict(document)

            file.write(
                json.dumps(record, ensure_ascii=False) + "\n"
            )


def read_documents(input_path: Path) -> list[Document]:
    """Read JSONL records and reconstruct the original documents."""

    documents = []

    with input_path.open("r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                record = json.loads(line)
                documents.append(Document(**record))

    return documents