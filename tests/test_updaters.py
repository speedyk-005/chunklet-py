import pytest

from chunklet import SelfTuningChunker
from chunklet.exceptions import InvalidInputError


@pytest.mark.parametrize(
    ("strategy", "expected"),
    [
        ("ema", 3.608),
        ("welford", 17 / 3),
        ("median", 4),
        (lambda history, prev, curr: curr, 11),
    ],
)
def test_metric_updater(strategy, expected):
    chunker = SelfTuningChunker(lang="en", updater=strategy)
    chunker.learned_state["code"]["max_lines"] = 1
    for value in (2, 4, 11):
        chunker._update_metric("code", "max_lines", value)
    state = chunker.learned_state
    assert state["code"]["max_lines"] == pytest.approx(expected)


def test_default_kama_after_warmup():
    chunker = SelfTuningChunker(lang="en")
    for value in range(10):
        chunker._update_metric("code", "max_lines", value)
    previous = chunker.learned_state["code"]["max_lines"]
    chunker._update_metric("code", "max_lines", 10)
    assert chunker.learned_state["code"]["max_lines"] == pytest.approx(
        previous + (2 / 3) ** 2 * (10 - previous)
    )


def test_unknown_updater():
    with pytest.raises(InvalidInputError):
        SelfTuningChunker(lang="en", updater="unknown")


@pytest.mark.parametrize("strategy", ["kama", "ema", "welford", "median"])
def test_first_chunk_with_updater(strategy):
    chunker = SelfTuningChunker(lang="en", updater=strategy)
    chunks = chunker.chunk_text(
        "This is a sentence. This is another sentence.", file_type="document"
    )
    assert chunks
    assert chunker.histories[("document", "max_sentences")]
    assert chunker.learned_state["document"]["max_sentences"] >= 1
