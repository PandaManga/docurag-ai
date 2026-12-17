import re
from dataclasses import replace
from app.ingestion.models import Document
from pathlib import Path


INCLUDE_PATTERN = re.compile(
    r"\{(?P<stars>\*{1,2})[ \t]+"
    r"(?P<reference>[^\r\n]+?)[ \t]*(?P=stars)\}"
)


def select_lines(content: str, selection: str) -> str:
    """Extract specific lines or inclusive line ranges."""

    lines = content.splitlines()
    selected = []

    for item in selection.split(","):
        start, separator, end = item.strip().partition(":")

        first = int(start)
        last = int(end) if separator else first

        if not 1 <= first <= last <= len(lines):
            raise ValueError(f"Invalid line range: {item}")

        # Documentation uses line numbers starting at 1.
        selected.extend(lines[first - 1:last])

    return "\n".join(selected)


def expand_code_references(
    content: str,
    repo_root: Path
) -> tuple[str, list[str]]:
    """Replace external code references with their source content."""

    unresolved = []

    def replace_reference(match: re.Match) -> str:
        reference = match.group("reference").strip()
        parts = reference.split(maxsplit=1)

        if not parts:
            unresolved.append(reference)
            return match.group(0)

        source_path = parts[0]
        options = parts[1] if len(parts) > 1 else ""

        path_match = re.fullmatch(
            r"(?:\.\./|\./)*(docs_src|fastapi/openapi)/(.+)",
            source_path
        )

        if not path_match:
            unresolved.append(reference)
            return match.group(0)

        # Resolve references from the supported source directories.
        source_root = (repo_root / path_match.group(1)).resolve()
        file = (source_root / path_match.group(2)).resolve()

        # Prevent references from accessing files outside the source directory.
        if not file.is_relative_to(source_root) or not file.is_file():
            unresolved.append(reference)
            return match.group(0)

        try:
            code = file.read_text(encoding="utf-8")

            selection = re.search(r"ln\[([^\]]+)\]", options)

            if selection:
                code = select_lines(code, selection.group(1))

        except (OSError, UnicodeError, ValueError):
            unresolved.append(reference)
            return match.group(0)

        language = "python" if file.suffix == ".py" else ""

        return f"\n```{language}\n{code.rstrip()}\n```\n"

    processed = INCLUDE_PATTERN.sub(replace_reference, content)

    return processed, unresolved

def clean_terminal_markup(content: str) -> str:
    """Remove presentation markup from terminal examples."""

    pattern = re.compile(
        r'^[ \t]*<div class="termy">[ \t]*\n'
        r'(.*?)'
        r'^[ \t]*</div>[ \t]*$',
        re.MULTILINE | re.DOTALL
    )

    def clean_block(match: re.Match) -> str:
        text = match.group(1)

        # Keep terminal output while removing visual formatting.
        text = re.sub(r"</?(?:font|span)\b[^>]*>", "", text)

        return text.strip("\n")

    return pattern.sub(clean_block, content)

def preprocess_documents(
    documents: list[Document],
    repo_root: Path
) -> tuple[list[Document], list[tuple[str, str]]]:
    """Prepare documents for indexing while preserving their metadata."""

    processed = []
    unresolved = []

    for document in documents:

        # Exclude the documentation project's LLM test file.
        if document.path == "docs/en/docs/_llm-test.md":
            continue

        content = clean_terminal_markup(document.content)

        content, missing = expand_code_references(
            content,
            repo_root
        )

        # Keep the original document unchanged.
        processed.append(
            replace(document, content=content.strip())
        )

        for reference in missing:
            unresolved.append((document.path, reference))

    return processed, unresolved