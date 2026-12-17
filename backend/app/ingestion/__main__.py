import subprocess

from app.core.config import BASE_DIR
from app.ingestion.loader import load_documents
from app.ingestion.preprocessor import preprocess_documents
from app.ingestion.storage import save_documents, read_documents


VERSION = "0.168.1"
EXPECTED_REVISION = "37949d8ed5ff3be17e3ef776e8dd41f991707001"


def main() -> None:
    """Run the FastAPI documentation ingestion pipeline."""

    repo_root = BASE_DIR / "data/raw/fastapi"
    output_path = BASE_DIR / f"data/processed/fastapi-{VERSION}.jsonl"

    # Verify that the local documentation matches the expected revision.
    revision = subprocess.check_output(
        ["git", "-C", str(repo_root), "rev-parse", "HEAD"],
        text=True
    ).strip()

    if revision != EXPECTED_REVISION:
        raise RuntimeError(f"Unexpected documentation revision: {revision}")

    documents = load_documents(
        repo_root,
        VERSION,
        revision
    )

    processed, unresolved = preprocess_documents(
        documents,
        repo_root
    )

    # Do not persist incomplete or empty documents.
    if unresolved:
        raise RuntimeError(f"Unresolved references: {unresolved}")

    if not processed or any(not doc.content.strip() for doc in processed):
        raise RuntimeError("No valid documents or empty content detected")

    save_documents(processed, output_path)

    restored = read_documents(output_path)

    if restored != processed:
        raise RuntimeError("Document storage validation failed")

    print("Ingestion completed")
    print("Source documents:", len(documents))
    print("Processed documents:", len(processed))
    print("Excluded documents:", len(documents) - len(processed))
    print("Unresolved references:", len(unresolved))
    print("Output:", output_path)


if __name__ == "__main__":
    main()