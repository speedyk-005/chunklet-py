"""Example: Local keyword retrieval with verifiable source spans.

Index a tiny synthetic collection using DocumentChunker. Retrieve evidence
passages with a source ID and half-open character offsets. Before indexing,
check that the reported span reproduces the chunk exactly; skip and count
chunks that cannot be cited exactly.

This is a lexical retrieval demo, not semantic search or answer verification.
It uses no external files, model, vector database, or API key.

Prerequisites:
    pip install chunklet-py

Run:
    python examples/source_linked_retrieval.py

Expected output with the example documents (chunklet-py 3.0.1):
    Indexed 5 exact-span passages; skipped 1.
    Query: refunds business days
    [returns.txt:38:79] Refunds arrive within five business days.
    Query: lunar orbit
    No matching evidence.

The skipped passage starts with a literal ellipsis. A chunker may interpret
it as a continuation marker when reporting the span. Inspect the actual
count rather than assuming that every chunk is citable. Edit SAMPLE_DOCS
and SAMPLE_QUERIES to try other texts.
"""

import re
from dataclasses import dataclass

from chunklet import DocumentChunker

SAMPLE_DOCS = {
    "returns.txt": (
        "Items can be returned within 30 days. "
        "Refunds arrive within five business days."
    ),
    "shipping.txt": (
        "Orders ship within two business days. Express parcels arrive the next day."
    ),
    # A literal ellipsis may be treated as a continuation marker.
    "support.txt": "...Keep the original receipt. Contact support for exceptions.",
}
SAMPLE_QUERIES = ("refunds business days", "lunar orbit")


@dataclass(frozen=True)
class Evidence:
    """An exact excerpt and its location in a source document."""

    source: str
    start: int
    end: int
    text: str


def build_index(documents: dict[str, str]) -> tuple[list[Evidence], int]:
    """Build a source-linked index, counting chunks with inexact metadata."""
    chunker = DocumentChunker(lang="en", max_sentences=1, overlap_percent=0)
    index = []
    skipped = 0

    for source, text in sorted(documents.items()):
        chunks = chunker.chunk_text(text, base_metadata={"source": source})
        for chunk in chunks:
            span = chunk.metadata.get("span")
            if (
                chunk.metadata.get("source") != source
                or not isinstance(span, (list, tuple))
                or len(span) != 2
            ):
                skipped += 1
                continue

            start, end = span
            # A splitter may normalize text, so do not blindly trust offsets.
            if (
                type(start) is not int
                or type(end) is not int
                or not 0 <= start < end <= len(text)
                or text[start:end] != chunk.content
            ):
                skipped += 1
                continue

            index.append(Evidence(source, start, end, text[start:end]))

    return index, skipped


def terms(text: str) -> set[str]:
    """Tokenize text for simple case-insensitive lexical matching."""
    return set(re.findall(r"\w+", text.casefold()))


def retrieve(index: list[Evidence], query: str) -> list[Evidence]:
    """Return passages containing every query term, in stable source order."""
    required = terms(query)
    if not required:
        return []

    hits = [item for item in index if required <= terms(item.text)]
    return sorted(hits, key=lambda item: (item.source, item.start, item.end))


def main() -> None:
    index, skipped = build_index(SAMPLE_DOCS)
    print(f"Indexed {len(index)} exact-span passages; skipped {skipped}.")

    for query in SAMPLE_QUERIES:
        print(f"Query: {query}")
        hits = retrieve(index, query)
        if hits:
            for hit in hits:
                print(f"[{hit.source}:{hit.start}:{hit.end}] {hit.text}")
        else:
            print("No matching evidence.")


if __name__ == "__main__":
    main()
