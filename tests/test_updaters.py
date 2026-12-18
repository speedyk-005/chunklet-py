import pytest

from chunklet.exceptions import InvalidInputError
from chunklet.self_tuning_chunker import (
    EMAUpdater,
    KAMAUpdater,
    MetricUpdater,
    SelfTuningChunker,
    SlidingMedianUpdater,
    WelfordUpdater,
)


@pytest.mark.parametrize(
    ("strategy", "expected"),
    [
        (EMAUpdater(), 3.608),
        (WelfordUpdater(), 17 / 3),
        (SlidingMedianUpdater(), 4),
        (SlidingMedianUpdater(window=2), 7.5),
        (EMAUpdater(alpha=1), 11),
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


@pytest.mark.parametrize(
    "strategy", [KAMAUpdater(), EMAUpdater(), WelfordUpdater(), SlidingMedianUpdater()]
)
def test_first_chunk_with_updater(strategy):
    chunker = SelfTuningChunker(lang="en", updater=strategy)
    chunks = chunker.chunk_text(
        "This is a sentence. This is another sentence.", file_type="document"
    )
    assert chunks
    assert chunker.histories[("document", "max_sentences")]
    assert chunker.learned_state["document"]["max_sentences"] >= 1


def test_configurable_kama():
    updater = KAMAUpdater(er_period=2, fast_period=1, slow_period=3)
    assert updater.update([2, 4], 2) == 3
    assert updater.update([2, 4, 6], 3) == 6
    assert updater.update([6, 6, 6], 2) == 3


@pytest.mark.parametrize(
    "factory",
    [
        lambda: KAMAUpdater(er_period=0),
        lambda: KAMAUpdater(fast_period=4, slow_period=3),
        lambda: EMAUpdater(alpha=0),
        lambda: EMAUpdater(alpha=1.1),
        lambda: SlidingMedianUpdater(window=0),
        lambda: SlidingMedianUpdater(window=1.5),
    ],
)
def test_invalid_parameters(factory):
    with pytest.raises(ValueError):
        factory()


def test_custom_strategy_receives_independent_histories():
    class Maximum(MetricUpdater):
        def update(self, history, previous):
            return max(history)

    chunker = SelfTuningChunker(lang="en", updater=Maximum())
    chunker._update_metric("code", "max_tokens", 100)
    chunker._update_metric("document", "max_tokens", 20)
    chunker._update_metric("code", "max_tokens", 50)
    assert chunker.learned_state["code"]["max_tokens"] == 100
    assert chunker.learned_state["document"]["max_tokens"] == 20
    assert chunker.histories[("code", "max_tokens")] == [100, 50]
