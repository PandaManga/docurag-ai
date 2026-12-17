import pytest

from app.ingestion.loader import load_documents, extract_title
from app.ingestion.preprocessor import (
    select_lines,
    expand_code_references,
    clean_terminal_markup,
    preprocess_documents
)
from app.ingestion.storage import save_documents, read_documents


@pytest.fixture
def source_repo(tmp_path):
    """Create a small documentation repository for testing."""

    docs = tmp_path / "docs/en/docs"
    examples = tmp_path / "docs_src"
    openapi = tmp_path / "fastapi/openapi"

    docs.mkdir(parents=True)
    examples.mkdir()
    openapi.mkdir(parents=True)

    (docs / "guide.md").write_text(
        "# Guide { #guide }\n\n"
        "Example documentation.\n\n"
        "{* ../../docs_src/example.py ln[1:2] *}",
        encoding="utf-8"
    )

    (docs / "_llm-test.md").write_text(
        "# LLM test file",
        encoding="utf-8"
    )

    (examples / "example.py").write_text(
        "a = 1\nb = 2\nprint(a + b)",
        encoding="utf-8"
    )

    (openapi / "docs.py").write_text(
        "value = 10\nprint(value)",
        encoding="utf-8"
    )

    return tmp_path


def test_load_documents(source_repo):
    documents = load_documents(
        source_repo, "1.0", "test-revision"
    )

    assert len(documents) == 2

    document = next(
        doc for doc in documents if doc.title == "Guide"
    )

    assert document.source == "fastapi"
    assert document.version == "1.0"
    assert document.path == "docs/en/docs/guide.md"
    assert document.url.endswith(document.path)


def test_missing_document_directory(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_documents(tmp_path, "1.0", "test-revision")


def test_title_fallback():
    assert extract_title("No heading", "example") == "example"


def test_select_lines():
    content = "first\nsecond\nthird"

    assert select_lines(content, "1:2") == "first\nsecond"
    assert select_lines(content, "2") == "second"
    assert select_lines(content, "1,3") == "first\nthird"


@pytest.mark.parametrize("selection", ["0", "3:1", "4"])
def test_invalid_line_selection(selection):
    with pytest.raises(ValueError):
        select_lines("first\nsecond\nthird", selection)


def test_openapi_reference(source_repo):
    content = "{* ../../fastapi/openapi/docs.py *}"

    processed, unresolved = expand_code_references(
        content, source_repo
    )

    assert "value = 10" in processed
    assert unresolved == []


def test_missing_reference(source_repo):
    content = "{* ../../docs_src/missing.py *}"

    processed, unresolved = expand_code_references(
        content, source_repo
    )

    assert processed == content
    assert len(unresolved) == 1


def test_reference_outside_source(source_repo):
    # A file outside the allowed directory must not be included.
    (source_repo / "private.py").write_text(
        "private_content",
        encoding="utf-8"
    )

    content = "{* ../../docs_src/../private.py *}"

    processed, unresolved = expand_code_references(
        content, source_repo
    )

    assert "private_content" not in processed
    assert len(unresolved) == 1


def test_clean_terminal_markup():
    content = (
        '<div class="termy">\n'
        '<font color="green">uv run fastapi</font>\n'
        '</div>\n'
        '<div class="example">Keep this</div>'
    )

    cleaned = clean_terminal_markup(content)

    assert "uv run fastapi" in cleaned
    assert "<font" not in cleaned
    assert 'class="termy"' not in cleaned
    assert '<div class="example">Keep this</div>' in cleaned


def test_preprocess_documents(source_repo):
    documents = load_documents(
        source_repo, "1.0", "test-revision"
    )

    processed, unresolved = preprocess_documents(
        documents, source_repo
    )

    assert len(processed) == 1
    assert unresolved == []

    original = next(
        doc for doc in documents if doc.title == "Guide"
    )

    assert processed[0].title == original.title
    assert "a = 1\nb = 2" in processed[0].content
    assert "print(a + b)" not in processed[0].content
    assert "{*" in original.content


def test_document_storage(source_repo, tmp_path):
    documents = load_documents(
        source_repo, "1.0", "test-revision"
    )

    output = tmp_path / "output/documents.jsonl"

    save_documents(documents, output)
    restored = read_documents(output)

    assert output.is_file()
    assert restored == documents
    