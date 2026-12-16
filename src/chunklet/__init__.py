"""
Chunklet: Advanced Text, Code, and Document Chunking for LLM Applications

A comprehensive library for semantic text segmentation, interactive chunk visualization,
and multi-format document processing. Split content intelligently across 50+ languages,
visualize chunks in real-time, and handle various file types with flexible,
context-aware chunking strategies.

Key Features:

- Sentence splitting: Multilingual text segmentation across 50+ languages
- Semantic chunking: DocumentChunker and CodeChunker
- Interactive visualization: Web-based chunk exploration and parameter tuning
- Multi-format support: Text, code, PDF, DOCX, EPUB, and more
- Batch processing: Memory-optimized generators with flexible error handling
"""

import importlib
import typing
from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("chunklet-py")
except PackageNotFoundError:  # pragma: no cover
    __version__ = "0.0.0"

from .exceptions import (
    CallbackError,
    ChunkletError,
    FileProcessingError,
    InvalidInputError,
    MissingTokenCounterError,
    TokenLimitError,
    UnsupportedFileTypeError,
)

__all__ = [
    "ChunkletError",
    "InvalidInputError",
    "MissingTokenCounterError",
    "UnsupportedFileTypeError",
    "TokenLimitError",
    "FileProcessingError",
    "CallbackError",
    "SentenceSplitter",
    "DocumentChunker",
    "SelfTuningChunker",
    "MetricUpdater",
    "KAMAUpdater",
    "EMAUpdater",
    "SlidingMedianUpdater",
    "WelfordUpdater",
    "CodeChunker",
    "Visualizer",
]


# Map the public names to their sub-module locations
_LOOKUP = {
    "SentenceSplitter": "chunklet.sentence_splitter",
    "DocumentChunker": "chunklet.document_chunker",
    "SelfTuningChunker": "chunklet.self_tuning_chunker",
    "MetricUpdater": "chunklet.self_tuning_chunker.updaters",
    "KAMAUpdater": "chunklet.self_tuning_chunker.updaters",
    "EMAUpdater": "chunklet.self_tuning_chunker.updaters",
    "SlidingMedianUpdater": "chunklet.self_tuning_chunker.updaters",
    "WelfordUpdater": "chunklet.self_tuning_chunker.updaters",
    "CodeChunker": "chunklet.code_chunker",
    "Visualizer": "chunklet.visualizer",
}


def __getattr__(name: str) -> typing.Any:
    """Dynamically imports and returns chunking components when accessed.

    This function implements lazy loading for chunking components. When a user
    accesses an attribute that isn't directly defined in this module, Python calls
    this function to resolve the attribute.

    Args:
        name: The name of the attribute being accessed (e.g., "DocumentChunker", "CodeChunker").

    Returns:
        The requested chunking component from its respective submodule.

    Raises:
        AttributeError: If the requested component is not found in _LOOKUP.
    """
    if name in _LOOKUP:
        module = importlib.import_module(_LOOKUP[name], __package__)
        return getattr(module, name)

    raise AttributeError(f"module {__name__} has no attribute {name}")


# Optional: Helping IDEs with autocompletion
def __dir__():
    return sorted(list(globals().keys()) + list(_LOOKUP.keys()))
