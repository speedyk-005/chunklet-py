from bisect import bisect_left


class DeterministicSpanFinder:
    """
    Find a substring span within full text, ignoring non-alphanumeric characters.

    This is a deterministic alternative to regex-based span finding, providing
    ~2x performance improvement by avoiding backtracking and complex pattern matching.
    """

    __slots__ = ("full_text", "cleaned_full_text", "index_map", "_last_end")

    def __init__(self, text: str):
        """
        Initialize the span finder.

        Args:
            text: The full text to search within.
        """
        self.full_text = text
        self.cleaned_full_text, self.index_map = self._build_index_map(text)
        self._last_end = 0

    def _build_index_map(self, text: str) -> tuple[str, list[int]]:
        """Build a cleaned text string and index map for fast searching."""
        index_map = []
        chars = []

        for i, ch in enumerate(text):
            if ch.isalnum() or ch == "#":
                chars.append(ch)
                index_map.append(i)

        return "".join(chars), index_map

    @staticmethod
    def _normalize(text: str) -> str:
        return "".join(ch for ch in text if ch.isalnum() or ch == "#")

    def _include_edge(self, boundary: int, edge: str, *, left: bool, limit: int) -> int:
        """Include matching edge punctuation, allowing splitter whitespace changes."""
        pos = boundary
        for ch in reversed(edge) if left else edge:
            if ch.isspace():
                continue
            while pos != limit:
                source_ch = self.full_text[pos - 1 if left else pos]
                pos += -1 if left else 1
                if not source_ch.isspace():
                    if source_ch != ch:
                        return boundary
                    break
            else:
                return boundary
        return pos

    def find_span(self, text: str, *, overlap: str = "") -> tuple[int, int]:
        """Find this chunk in source order, returning a half-open character span.

        An overlap prefix explicitly carried from the previous chunk is allowed
        to reuse its source text. Identical content alone does not imply overlap.
        """
        stripped = text.strip()
        cursor = self._last_end
        clean_cursor = None

        if overlap:
            clean_cursor = bisect_left(self.index_map, cursor)
            prefix = self._normalize(overlap)
            # The splitter may have changed whitespace or punctuation, so rewind
            # by the number of retained characters, not the generated string length.
            if prefix and self.cleaned_full_text.endswith(prefix, 0, clean_cursor):
                clean_cursor -= len(prefix)
                cursor = self.index_map[clean_cursor]
                leading = overlap.strip().partition(prefix[0])[0]
                cursor = self._include_edge(cursor, leading, left=True, limit=0)
            elif not prefix:
                cursor = self._include_edge(cursor, overlap, left=True, limit=0)

        start = cursor
        if stripped:
            while start < len(self.full_text) and self.full_text[start].isspace():
                start += 1
        if self.full_text.startswith(stripped, start):
            end = start + len(stripped)
        elif cleaned := self._normalize(stripped):
            if clean_cursor is None:
                clean_cursor = bisect_left(self.index_map, cursor)
            pos = self.cleaned_full_text.find(cleaned, clean_cursor)
            if pos == -1:
                return -1, -1
            start = self.index_map[pos]
            end = self.index_map[pos + len(cleaned) - 1] + 1
            # Retain literal edge punctuation if present, but never swallow an
            # unrelated source character to compensate for removed separators.
            leading = stripped.partition(cleaned[0])[0]
            trailing = stripped.rpartition(cleaned[-1])[2]
            start = self._include_edge(start, leading, left=True, limit=cursor)
            end = self._include_edge(
                end, trailing, left=False, limit=len(self.full_text)
            )
        else:
            # Punctuation-only chunks still have an exact span, or no match.
            start = self.full_text.find(stripped, cursor)
            if start == -1:
                return -1, -1
            end = start + len(stripped)

        self._last_end = end
        return start, end


if __name__ == "__main__":  # pragma: no cover
    finder = DeterministicSpanFinder(
        "Hello, world! This is a test... Python3.10 is great, right? Yes--no maybe!"
    )
    print(finder.find_span("Hello, world"))  # new punctuation
    print(finder.find_span("Python310 is great, right"))  # multiple punctuation
    print(finder.find_span("Yes--no maybe"))  # em-dash
    print(finder.find_span("doesn't exist"))  # not found
