# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),  
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### Added
- **SelfTuningChunker metric updaters**: Select KAMA (default), EMA, Welford mean, sliding median, or a custom `MetricUpdater` subclass to update learned metrics.
- **SelfTuningChunker calibration**: `fit()` learns from sample files and texts without chunking them, and the `frozen` attribute keeps the learned state from changing afterwards.

### Changed
- **yasbd supported languages**: Read the supported language codes from `yasbd.SUPPORTED_LANGUAGES` instead of the deprecated `get_supported_langs()`, and require `yasbd-lib>=1.1.0,<2.0`.

### Fixed
- **Windows multiprocessing**: Made the batch result/exception wrapper picklable so `chunk_files()` works with spawned workers.

---

## [3.0.1] - 2026-10-01

### Fixed
- **Language detection compatibility**: Fixed a runtime crash on Android/Pydroid3 when `py3langid` loads its model through `numpy.load()`. The lazy loader now uses a temporary file strategy that preserves a valid `.name` attribute and avoids `AttributeError: 'int' object has no attribute 'endswith'`.

---

## [3.0.0] - 2026-10-01

### Added
- **base_metadata parameter**: `CodeChunker.chunk_text` and `CodeChunker.chunk_texts` now accept a `base_metadata` dict merged into every chunk's metadata, matching `DocumentChunker.chunk_text`/`chunk_texts`.
- **SelfTuningChunker**: Self-tuning chunker for mixed text/code corpora. Classifies each source as document or code (extension, binary sniff, then content heuristics), learns per-profile structural metrics via a Kaufman Adaptive Moving Average (KAMA), and sizes chunk boundaries from the learned state instead of fixed limits.

### Changed
- **CodeChunke no longer emits "N/A" for source**: To match `DocumentChunker` chunk_text methods.
- **Chunker configs moved to the constructor**: Sizing/tuning parameters are now set at `__init__` instead of per call:
  `max_tokens`, `max_sentences`, `max_section_breaks`, `overlap_percent`, and `lang` are now set at construction instead of passed to the chunking/splitting methods.
- **`DotDict.to_dict()` renamed to `to_std_dict()`** (also on `DotList`): `DotDict` already subclasses `dict`, so `to_dict()` was a misleading name for a conversion to *standard* containers. Only needed when a consumer requires exact types, e.g. `yaml.dump()` emits `!!python/object` tags for dict subclasses.
- **Mutability Constraints**: Constraints are now plain attributes on the chunker. Mutating a validated constraint (e.g., `chunker.max_sentences = 4`) re-runs constraint validation, and `DocumentChunker` delegates these attributes to its internal plain-text chunker.
- **lang is no longer required to default to `"auto"`**: `lang` is now a required argument with no default.
  - `py3langid` is no longer a hard dependency (it's an optional extra called `[lang-detect]`), needed only when using `lang="auto"`.
  - **Visualizer**: The visualizer's document chunker now defaults to `lang="en"` instead of `"auto"`.
  - **SentenceSplitter**: Removed the warning emitted on first use with `lang="auto"` ("Consider setting the `lang` parameter to a specific language"). The detected language and confidence are still logged at `verbose` level.
- **show_progress defaults to `False`**: Batch methods chunking methods no longer show a progress bar by default.
- **indic-nlp-library is now an optional extra**: Moved out of the core dependencies into the `[indic]` extra. Install with `pip install 'chunklet-py[indic]'` for Indic language support.
- **Extras consolidated**: The `structured-document` extra is renamed to `struct-doc` (`pip install 'chunklet-py[struct-doc]'`). The `document` alias for it and the `visualization` extra are removed; the `viz` extra now carries the visualizer dependencies directly.

### Fixed
- **UniversalSplitter**:
  - non-latin sentences (e.g. Chinese) with no whitespace between them now split correctly.
  - Regex patterns hoisted to module-level constants so they compile once at import time instead of on every instance creation.
- **Plain text chunker**: When a sentence is split mid-way on the token limit, its unfitted remainder now opens the next chunk instead of the full sentence being re-appended on top of the overlap clause. Fixes duplicated clauses and unresolved `(-1, -1)` spans in token-limited chunking.
- **Span finder**:
  - The normalized search keeps `#` from Markdown headings, so a chunk starting with a heading reports a span that includes the heading marker instead of starting after it.
  - Repeated text now resolves to its own occurrence instead of reusing the first matched span. The finder tracks the end of the last match and starts exact-match searches from there.
- **DocumentChunker**: `chunk_file` now handles streaming processors (PDF, DOCX, EPUB, ODT) directly instead of raising `UnsupportedFileTypeError` and pointing users at `chunk_files`. A single streaming file is chunked via the batch pipeline internally.

### Removed
- **Deprecated APIs**: Removed the aliases deprecated in v2.2.0 ahead of the v3.0.0 release:
  - `chunk()` and `batch_chunk()` from `DocumentChunker` and `CodeChunker`
  - `split` in `BaseSplitter.split()`
  - `PlainTextChunker` public import from `chunklet`
- **Custom sentence splitter registry**: Removed `custom_splitter_registry` and `CustomSplitterRegistry` (and the underlying `BaseSplitter` abstract class). Custom splitters are no longer supported; `SentenceSplitter` always uses its built-in handlers with a universal fallback.
- **Document processor registry global**: Removed the global `custom_processor_registry` singleton. `CustomProcessorRegistry` is now a plain instance you create and pass to `DocumentChunker(processor_registry=...)`.
- **sentence_splitter constructor parameter**: Removed from `DocumentChunker` and `PlainTextChunker`; both now always use a default `SentenceSplitter`.
- **`offset` parameter**: Removed from `DocumentChunker` and `PlainTextChunker`, from the `--offset` CLI flag, and from the visualizer's document chunker form.
- **Hard dependency on `py3langid` and `indic-nlp-library`**: No longer installed by default. Both pulled in heavy dependencies (`numpy`, `pandas`, `morfessor`) that most users don't need. They're now optional extras and this significantly reduces the default install size.
- **SentenceSplitter.detected_top_language()**: Removed as a public method. Language detection is now the standalone `detect_top_language()` in `chunklet.common.lang_detection`. (Before v2 it lived in `chunklet.utils` as `detect_text_language`.)
- **`DotDict` serialization methods**: Removed `to_json()`, `to_yaml()`, `to_toml()`, and `to_msgpack()` from `DotDict`. They existed only for `python-box` API compatibility and had no callers in the library. Use `json.dumps(chunk)` and friends instead.

---

## [2.4.3] - 2026-09-02

### Changed
- **Tightened dependency constraints**: Pinned `py3langid` to `<=0.3.0` and `yasbd-lib` to `<1.0` to lock in the compatible, tested upstream versions.

---

## [2.4.2] - 2026-07-29

### Fixed
- **EML processor**: Fixed metadata extraction to capture all header fields (subject, from, to, cc, date) instead of only the body. Thanks [@AkshatSharma25](https://github.com/AkshatSharma25).

---

## [2.4.0] - 2026-07-27

### Added
- **EML Processor**: New `EmlProcessor` for RFC 822 email files. Extracts plain-text body and metadata (subject, from, to, cc, date, attachments) via `mailparse`.
- **PPTX Processor**: New `PPTXProcessor` for PowerPoint files. Extracts slide content, tables, charts, and presenter notes via `python-pptx`.
- **Markdown Table Utility**: New `build_md_table()` in `chunklet.document_chunker.md_table`. Shared pipe-table builder used by CSV/XLSX and PPTX table extraction.

### Changed
- **Sentence splitting**: Replaced `pysbd` and `sentsplit` with `yasbd-lib`. 39 built-in languages vs pysbd's 23, ~8× faster, higher accuracy. Total supported languages went from 53 to 62.
- **Code chunker**: Extracted `_handle_oversized_snippet` from `_group_by_chunk`.
- **PPTX processor**: Simplified `_extract_text` (extracted `_is_template_placeholder` helper). Split `_extract_chart` into `_safe_chart_title` and `_plot_to_table`, now uses `build_md_table`.
- **CLI split output**: Shows detected language code instead of raw `--lang` flag.
- **Span finder**: Used walrus operator and dropped redundant `in`-check.

### Fixed
- **Visualizer**: Added `<label for="fileInput">` for screen-reader accessibility.
- **Sentence terminators**: Removed inverted punct (`¡`, `¿`) from global sentence terminators. They're opening marks in Spanish, not closing marks.
- **Code chunker**: Fixed duplicate function signature in `_split_oversized` when a decorator precedes a class.

### Removed
- **Dependencies**: `pysbd`, `sentsplit`, and `tabulate2`.

---

## [2.4.1] - 2026-07-29

### Fixed
- **EML processor**: Fixed metadata extraction to capture all header fields (subject, from, to, cc, date) instead of only the body. Thanks [@AkshatSharma25](https://github.com/AkshatSharma25).

---

## [2.3.2] - 2026-06-02

### Added
- **DotDict Serialization**: Vendored `dotdict3` as `chunklet.common.dotdict` with Box-compatible `to_dict()`, `to_json()`, `to_yaml()`, `to_toml()`, and `to_msgpack()` methods. Fixes `.to_dict()` crash in CLI (`#40`).

### Changed
- **Dependencies**: Removed external `dotdict3` dependency (code now vendored in-tree).

### Fixed
- **CLI**: `.to_dict()` now works on chunk objects, fixing `AttributeError` when using `--metadata` or `--destination` flags.

---

## [2.3.1] - Unreleased

### Fixed
- **Dependencies**: Fixed `sentencex` platform markers for Android detection (`sys_platform` + `platform_machine`). ARM Linux devices (Raspberry Pi, etc.) also get legacy `sentencex<=0.6.1` without Rust bindings as a side effect (temporary).
- **Code**: Fixed `DotDict()` TypeError on `dotdict3 < 1.4.2` by using `DotDict({})` instead.

---

## [2.3.0] - 2026-04-19

### Added
- **Sentence Splitting**:
  - Added missing terminators: ¡ ¿ ︕ ︖ ︒
  - Added regex support for non-Latin scripts (`\p{Lo}` and `\p{Lt}` for other letters)
- **Visualizer Encoding**:
  - Added `msgpack` library for MessagePack encoding on server
  - Added `@msgpack/msgpack` JS library (3.1.3) on client with SRI for secure decoding
- **CI**:
  - Added dependabot configuration for GitHub Actions and pip dependencies
  - Optimized CI to run coverage only on Python 3.12 (reduces CI time for other versions)
- **Installation**: Added `viz` as alias for `visualization` extra

### Changed
- **Visualizer API Content Negotiation**:
  - Added HTTP Accept header content negotiation to `/api/chunk` endpoint
  - Clients can request MessagePack via `Accept: application/msgpack` header
- **Core Performance Overhaul**:
  - Replaced regex-based `_find_span` with deterministic finder (~2x faster span detection, avoiding regex backtracking)
  - Switched from `regex` library to stdlib `re` - ~2x faster for simple patterns
  - Replaced `box` library with `dotdict3` - 12x faster (0.467s vs 0.039s per 10k accesses)
  - Switched from JSON to MessagePack encoding in visualizer (~30-50% smaller payloads, faster encoding)
  - Added `@lru_cache(maxsize=52)` on `_get_special_lang_handler` for caching handler lookups
  - Added explicitly MessagePack requests for visualizer when triggered via cli (~30-50% smaller payloads, faster encoding)
- **Fallback Splitter**: Renamed `FallbackSplitter` to `_clean_sentences` (works for 50+ languages)
- **SentenceSplitter Rename**: Renamed `_filter_sentences` method to `split_text`
- **Lazy Imports**:
  - Changed from eager imports to lazy imports for splitter libraries
  - Changed Handler Lookup from dict-based to method-based for more control
- **Validation Refactor**:
  - Shifted from runtime `restricted_iterable` to static `TypeAlias` (IterableOfStr/Path). Reduces logic (~35 to ~15 lines), improve IDE type inference and static analysis.
  - Integrated `reprlib` in `pretty_errors` for efficient collection truncation.
- **Naming and Code Quality**:
  - Renamed internal methods and variables for clarity
  - Added `ExtractionState` TypedDict in `_code_structure_extractor.py` for type safety
  - Simplified logic with early returns and `next()`
  - Cleaned up stale and obvious comments
  - Removed redundant type hints from docstrings (type info already in function signatures)

### Fixed
- **Registry Error Messages**: Fixed TypeError when registering callables without `__name__` (e.g., `functools.partial`) by moving the params check after the resolved processor/splitter name.
- **CodeChunker Tree Hierarchy**: Fixed regression where methods in classes appeared under "global" instead of their class. Empty snippets were incorrectly popping namespaces from the tree.
- **SentenceSplitter Log Spam**: Fixed repeated warnings when lang='auto' is used repeatedly by tracking `_last_lang_used`.
- **sentsplit Support**: Added `setuptools>=64,<81` to build-system (was only in CI). Fixes `ModuleNotFoundError: No module named 'pkg_resources'`.
- **UniversalSplitter Quote/Paren Protection**: Preserves quoted text, parenthesized content, and numbered lists as single sentences with hash-based masking.

### Removed

- **Python 3.10 Support:** Dropped official support for Python 3.10 due to recurring CI hangs related to multiprocessing. Anyway Python 3.10 is approaching end-of-life.

---

## [2.2.0] - 2026-02-17

### Changed
- **API Unification**: Renamed chunking methods to `chunk_text`, `chunk_file`, `chunk_texts`, `chunk_files` following new base class interface, with deprecated wrappers for old `chunk` and `batch_chunk` methods (will be removed in v3.0.0)
- **PlainTextChunker Merge**: Moved PlainTextChunker into document_chunker as `_plain_text_chunker.py`, now accessible via DocumentChunker with deprecated import from top-level
- **SentenceSplitter Rename**: Renamed `split` method to `split_text` with deprecation warning
- **CodeChunker Renames**:
  - Renamed `MULTI_LINE_COMMENT` to `MULTI_LINE_COMM` for consistency
  - Renamed `CLOSURE` to `CLOSER` as it's a misconception
- **PlainTextChunker Improvements**:
  - Fixed `_find_span` to remove continuation markers before matching
  - Added `.strip()` to exact match for whitespace edge cases
  - Added budget cap at 60 to prevent extreme regex backtracking
- **Dependencies**: Added upper version bounds to all dependencies for better stability and reproducibility

### Added
- **Global Registry Instances**: Added global `custom_splitter_registry` and `custom_processor_registry` instances for easier customization
- **Tokenizer CLI Enhancements**:
  - Added `--tokenizer-timeout` / `-t` option (default: no timeout) for both `chunk` and `visualize` commands
  - Improved tokenizer error messages to distinguish between invalid output, timeout, and execution errors
  - Added `-h` as a shortcut for `--host` in the `visualize` command
  - Added `-l` as a shortcut for `--lang` and `-m` for `--metadata` in both `split` and `chunk` commands
- **Visualizer UI Redesign**:
  - Redesigned layout from 2-column to 3-row structure
  - Added scroll hint that shows only when modal has overflow
  - Fixed placeholder text centering in visualization box
  - Added chunk span pointer-events for better click handling
  - Added custom scrollbar styling
- **Added fullscreen mode** for visualization area with overlay toggle button. Uses browser native fullscreen API with modal dialogs properly rendered on top via Top Layer.
- **Visualizer Layout**:
  - Reduced top row height to 300px max for upload and instructions sections
  - Removed square constraint from upload area for better border adaptation
- **Improved Visualizer Error Handling**: Error messages now distinguish between server connection issues and file format errors, making troubleshooting easier for users.
- **Expanded CodeChunker Patterns**:
  - Added single-line comment patterns for **Forth** (`\|`).
  - Added support for **PHP 8 attributes** (`#[...]`) and **VB.NET metadata** (`<...>`).
  - Added `export` to namespace declarations and `component` to function modifiers for **ColdFusion** compatibility.
  - Added support for **Pascal-style** `BEGIN` and `END` (case-insensitive) as block delimiters.
  - Added open curly bracket in the function pattern to support more languages.
- **Multi-line String Protection**: Added MULTI_LINE_STRING_ASSIGN to prevent the extractor from splitting snippets inside large string blocks or triple-quotes.
- **Direct Import Support**: Enhanced lazy loading to support direct imports like `from chunklet import DocumentChunker` while maintaining performance optimizations

### Changed
- **CodeChunker Pattern Logic**:
  - Refactored `METADATA` regex to use recursive sub-routines, enabling proper handling of nested parentheses.
  - Reclassified **Nim** (`##`) and **Erlang** (`%%`) documentation comments as Style 2 line-prefixed comments for better chunk cohesion.
- **Code Extractor Architecture**:
  - Centralized structural state management within _handle_block_start, moving block_indent_level updates away from annotation handlers to follow SRP.
  - Refined the indentation "anchor" logic and guard clauses to correctly separate sibling methods while maintaining parent-child relations for nested closures.
- **Development Tooling**:
  - Replaced Flake8 + Black with **Ruff** for improved performance and unified tooling
  - Ruff provides 10-100x faster feedback cycles while maintaining all existing code quality standards

### Fixed
- **Dependency Fix**: Added `setuptools<81` to CI to fix `ModuleNotFoundError: No module named 'pkg_resources'` (sentsplit depends on deprecated pkg_resources removed in setuptools 81.0.0)
- **CodeChunker Annotation Remnants**:
  - Fixed remnants of annotation tags in output by using separate patterns for full-line vs inline comments
  - Only full-line comments are now annotated, inline comments stay with their code line
- **Visualizer CSS and Docstring Positioning**:
  - Optimized chunk span interactions by replacing layout-affecting borders with box-shadows for smooth, non-jumpy hover effects, custom scrollbar styling, and improved overlap visibility with consistent transitions across all states.
  - Fixed download and reveal buttons to remain enabled after processing chunks, rather than being disabled when no file is uploaded.

---

## [2.1.1] - 2025-12-21

### Fixed
- **Visualizer Static Files:** Fixed critical issue where the Chunk Visualizer static files (CSS, JS, HTML) were not being included in the PyPI package distribution, causing `RuntimeError: Directory does not exist` when running `chunklet visualize`. Added proper package data configuration to include `visualizer/static/*` files in the distribution.

---

## [2.1.0] - 2025-12-19

### Added
- **ODF Support:** Added full support for OpenDocument Text (.odt) files with a new `ODTProcessor` class using the `odfpy` library.
- **Table Processing:** Added support for CSV and Excel (.xlsx) files with automatic Markdown table conversion using the `tabulate2` library.
- **Character-Based Chunking:** Implemented 4k character chunking for DOCX and ODT processors to simulate page-sized segments and enhance parallel execution capabilities.
- **Automatic Encoding Detection:** Integrated charset-normalizer for intelligent text encoding detection in code and document processing, improving reliability by correctly reading files regardless of their encoding instead of assuming UTF-8.
- **Chunk Visualizer:** Added a comprehensive web-based visualizer interface for interactive text and code chunking with real-time visualization, parameter controls, and file upload capabilities.
- **CLI Visualize Command:** Added `chunklet visualize` command with options for host, port, tokenizer integration, and headless operation.

### Changed
- **Default `include_comments`:** Changed the default value of the `include_comments` parameter to `True` in the `CodeChunker.chunk()` method to align with most developer expectations for comprehensive code processing.
- **Base Chunker Inheritance:** Introduced a new `BaseChunker` abstract base class in `base_chunker.py` to standardize the interface for all chunkers.
- **PDF Processor Modularity:** Refactored `PDFProcessor.extract_text()` method for better modularity with improved text cleaning utilities.
- **Refactoring for Readability and Modularity:** Split functions into helpers across PlainTextChunker, CodeChunker, and CLI to reduce cognitive load. Improved variable names, added docstrings, and simplified conditionals for better codebase readability.
- **Documentation Updates:** Modified `cli.md` and `code_chunker.md` to clarify destination behavior, JSON output, and add new scenarios for better user guidance.
- **CLI Conditional Imports:** Improved CLI error handling with conditional imports for optional dependencies (document chunkers, code chunkers, visualizer) providing clear installation instructions when features are unavailable.

### Fixed
- **Code Chunker Issues:**
  - Fixed a classic Python closure bug in the code annotation loop. The original `pattern.sub(lambda match: self._annotate_block(tag, match), code)` caused the lambda to reference the final value of `tag` after the loop completed. Resolved by using the default argument trick to capture the current `tag` value at definition time.
  - Removed redundant string slicing logic where line de-annotation was called twice, creating ambiguity and potential "ghost slicing" issues.
  - Fixed bug in `_split_oversized()` where lines exceeding limits were skipped during chunk creation. Overflow lines were flushed but never added to any chunk, causing missing content in output.
  - Fixed issue where decorators (e.g., `@property`) were incorrectly separated from their associated functions into different chunks. Added proper flush conditions to ensure decorators group with their functions.
  - Fixed critical bug where path detection logic incorrectly called `is_path_like()` on Path objects instead of strings, causing validation errors when PosixPath objects were passed. Corrected the logic to properly check `isinstance(source, Path)` first, then only call `is_path_like()` on string inputs.
- **CLI Destination Logic:** Fixed out-of-design destination handling by removing input count restrictions, ensuring consistent JSON file output and directory handling.
- **CLI Path Validation Bug (#6):** Resolved TypeError where len(destination) was called on a PosixPath object. Thanks to [@arnoldfranz](https://github.com/arnoldfranz) for reporting this issue.
- **Document Chunker Batch Error Handling Bugs:** Fixed multiple bugs in `DocumentChunker._gather_all_data()` hidden due to missing test coverage: incorrect exception raising (`raise error` instead of `raise`), malformed logging format strings, KeyError when accessing path_section_counts for failed files, and missing early return when no files are successfully processed.

---

## [2.0.3] - 2025-11-21

### Fixed

- **Span Detection:** Fixed hardcoded distance limit that caused spans to always return (-1, -1) for longer text portions.
- **Accuracy:** Improved span detection with adaptive budget calculation and continuation marker handling.

### Changed

- **Find Span Logic:** Replaced fuzzysearch-based implementation with enhanced regex-based approach for better performance and accuracy.

### Removed

- **Dependencies:** Removed fuzzysearch dependency.

---

## [2.0.2] - 2025-11-20

### Fixed

- **Internal:** Removed debug print statements from the `_filter_sentences` method in `SentenceSplitter`.

---

## [2.0.1] - 2025-11-20

### Fixed

- **CLI Bug:** Fixed a critical unpacking bug in the `split` command. The line `sentences, confidence = splitter.split(...)` caused either a `ValueError` (wrong return count) or silent incorrect unpacking (first sentence string assigned to `sentences`, second to `confidence`). The fix separates language detection from sentence splitting.

---

## [2.0.0] - 2025-11-17

### Added

- **Code Chunker Introduction:** Introduced `CodeChunker`, a rule-based language agnostic chunker for syntax-aware chunking of source code.
- **Expanded Language Support:** Integrated `sentsplit`, `sentencex`, and `indic-nlp-library` for more accurate and comprehensive sentence splitting across a wider range of languages.
This officially boosts language support from 36+ to 50+.
- **Error Handling in batch methods**: Added an `on_errors` parameter to `batch_chunk` methods to allow for more flexible error handling (raise, skip, or break).
- **Document Chunker:** Introduced `DocumentChunker` to handle various file formats like `.pdf`, `.docx`, `.txt`, `.md`, `.rst`, `.rtf`, `.tex`, `.html/hml`, `.epub`.
- **Show Progress Parameter:** Added `show_progress` parameter to `batch_chunk` in `PlainTextChunker` to allow users to control the display of the progress bar.
- **Custom Processors:** Introduced support for custom document processors, allowing users to define their own logic for extracting text from various file types.
- **New Constraint Flags:** Introduced `max_section_breaks` for PlainTextChunker and DocumentChunker, and `max_lines` for CodeChunker, providing more granular control over chunking.
- **New Custom Exception Types:** Introduced more specific error types like `FileProcessingError`, `UnsupportedFileTypeError`, `TokenLimitError` and `CallbackError`.
  
### Changed

- **Project Restructuring:**
    - Renamed `src/chunklet/core.py` to `src/chunklet/plain_text_chunker.py`.
    - Renamed `Chunklet` class to `PlainTextChunker`.
- **CLI Refactoring:**
    - Simplified all input flags (--file, --dir, etc.) into a single --source (-s) flag, which accepts one or more paths (files or directories).
    - Combined the verbose --output-file and --output-dir into a single --destination (-d) flag, which automatically adapts to single-file output or multi-file directory writing.
    - Updated constraint flags to match the new constraint style (no `mode`, no default values for `max_tokens` and `max_sentences`).
- **Type Validation:** Replaced Pydantic BaseModel with `pydantic.validate_call` for lightweight and easier validation, centralizing runtime type checking.       
- **Sentence Splitter Refactoring:**
    - Refactored the `SentenceSplitter` to be more modular and extensible. The management of custom splitters has been moved to a new `registry` module, which provides a centralized way to register and use custom splitter functions.
    - Introduced a new way of registering custom splitters using the `register_splitter` function and the `@registered_splitter` decorator, replacing the old dictionary-based approach. This new API is more explicit, provides better validation, and is easier to use.
- **Improved FallbackSplitter:** Replaced the existing universal sentence splitter with a more robust, multi-stage version. The new splitter offers more accurate handling of abbreviations, numbered lists, and complex punctuation, and has a larger punctuation coverage, improving fallback support for unsupported languages.
- **SentenceSplitter Extraction:** The core sentence splitting logic, previously embedded within `PlainTextChunker`, has been extracted into a dedicated `SentenceSplitter` module. This improves modularity and reusability across the library.
- **Clause Delimiters**: Added ellipsis to the list of clause delimiters for more accurate chunking.
- **Batch Chunking Flexibility:** Modified `PlainTextChunker.batch_chunk` to accept any `Iterable` of strings for the `texts` parameter, instead of being restricted to `list`.
- **Memory Optimization:** Refactored all batch methods in the lib to fully utilize generators, yielding chunks one at a time to reduce memory footprint, especially for large documents. That also means you dont have to wait for the chunks fully be processed before start using them.
- **Code Quality:**
    - Fixed various `pyflakes` linting issues across the `src/` and `tests/` directories, improving code cleanliness.
    - Integrated `flake8` for code linting and updated `CONTRIBUTING.md` with instructions for running it.
- **Error rebranding:** Renamed `TokenNotProvidedError` to `MissingTokenCounterError` for clearer semantics and updated all relevant usages.
- **Error Handling:**
    - Modified `count_tokens` to return `CallbackError` instead of `ChunkletError`.
    - Re-parented `MissingTokenCounterError` under `InvalidInputError`.
- **Improved Error Messages:** Improved error messages across the library to be more user-friendly and provide hints for fixing the issues.  
- **Safer Tokenizer Command processing:** Changed `shell=True` to `shell=False` for the subprocess.run call in create_external_tokenizer for enhanced security and predictability. The shlex module is now implicitly used for command parsing when shell=False.
- **Improved chunking format:** Added a newline between sentences for structured chunking format output. This helps preserving original format better.
- **Grouping improvements:**
    - Improved logic for handling sentences that exceed max_tokens or max_sentences. The `_find_clauses_that_fit` method's output (fitted, unfitted) is now more accurately integrated, ensuring that sentences are correctly split and assigned to chunks.
    - Modified `_find_clauses_that_fit` to return a list of str instead of tuple[list[str]] (tuple of list of str) for easier control. That Ensures that unfitted sentences are properly joined and accounted for when starting a new chunk after an overlap.
    - Use incremental token recalculation for better performance.
    - Artifacts handling: Improved logic to gracefully handle and segment malformed or extreme text artifacts (e.g., massive URLs, base64 blocks, minified JSON) by applying a Greedy Token Cutoff. This ensures the chunker does not fail or produce overly large, unusable chunks when encountering long, unpunctuated strings.
- **Absolute Imports:** Converted all relative imports to absolute imports within the `chunklet` package for better clarity and to avoid potential import issues.
- **Continuation marker:** Improved the continuation marker logic and exposed it's value so users can define thier own or set it to an empty str to disabled it.

### Removed

- **Chunking Mode:** Removed the `mode` argument from the CLI and `PlainTextChunker`, as its functionality is now implicitly handled by other constraint flags (`max_tokens`, `max_sentences`, `max_section_breaks`).
- **Caching:** Removed the in-memory caching functionality to focus on raw performance optimization. the only part that still have caching is the utils `count_tokens`
- **Python 3.8 and 3.9 Support:** Dropped official support for Python 3.8 and 3.9. The minimum required Python version is now 3.10.
- **CLI Argument:** Removed the `--no-cache` command-line argument.
- **CLI Argument:** Removed the deprecated `--batch` argument.
- **Removed `preview_sentences` method:** The `preview_sentences` method was removed from `PlainTextChunker` as the `SentenceSplitter` is now exposed as a separate, dedicated utility.

---

## [1.4.0] - 2025-08-27

### Added

- **CLI Version Flag:** Implemented a `--version` flag to display the package version.
- **Version Attribute:** Added `__version__` to the `__init__.py` file.
- **CLI Directory Input:** Batch processing now supports reading input from a directory (`--input-dir`), automatically discovering `.txt` and `.md` files.
- **CLI Flexible Output:** Chunks can now be written to a specified output directory (`--output-dir`), with each chunk saved as a separate file (e.g., `filename_chunk_1.txt`).
- **CLI Input File Alias:** Added `--input-file` as an alias for `--file` for consistency with `--input-dir`.

### Changed

- **Project rebranding:** Renamed project from `chunklet` to `chunklet-py` to improve its online discovery and distinguish it from other unrelated projects that use the similar names.
- **CLI Output Formatting:** Added a newline between each chunk in console and single-file output for improved readability.
- **CLI Error Handling:** Improved the error message when no input arguments are provided, offering clearer guidance and examples.
- **CLI Deprecation Warning:** Introduced a deprecation warning when using `--batch` with `--file` (or `--input-file`), encouraging the use of `--input-dir` for batch processing.
- **Lazy Import of `mpire`:** Modified `core.py` to lazily import the `mpire` library, improving startup time by only importing it when batch processing is utilized. 

---

## [1.3.2] - 2025-08-25

### Changed 

- **Validation Error:** Improved the readability of validation error messages.
- 
### Fixed

- **Empty Chunk:** Resolved an issue where an empty chunk could be generated if the first sentence exceeded the `max_tokens` limit.
- **Hybrid Chunking:** Fixed a bug in hybrid chunking mode where chunking limits were not correctly applied, leading to chunks being larger than intended.
- **Custom Splitters:** Fixed an issue with custom splitters where extra spaces were added between sentences.
- **CLI SyntaxError:** Fixed a `SyntaxError` in the CLI due to an unterminated string literal.
- **Infinite Loop:** Fixed infinite loop bug caused by max sentences validation using 0 instead of 1 as minimum.

---

## [1.3.1] - 2025-08-23

### Added

- **PDF Chunking:** Added an example for PDF chunking.
- **PyPDF Import:** Added a `try...except` block for `pypdf` import in the example.
- **README Update:** Updated the `README.md` to include the PDF chunking example and added it to the ToC.

### Fixed

- **Python 3.9 Compatibility:** Refactored 'match' statement to 'if/elif/else' for Python 3.9 compatibility.
- **Core Warning:** Fixed a warning in `core.py` where `language` was used instead of `lang`.

---

## [1.3.0] - 2025-08-21

### Added

- **Custom Sentence Splitters:** Added support for integrating custom sentence splitting functions, allowing users to define their own logic for specific languages or requirements.
- **Robust fallback splitter:** Switched to a simpler, more robust and predictable sentence splitter fallback. Reduced over splitting and merging.  
- **Custom Exception Types:** Introduced `ChunkletError`, `InvalidInputError`, and `TokenNotProvidedError` for more specific and robust error handling across the library.
- **Progress Bar for Batch Processing**: Visual feedback for batch processing with a mpire progress bar.
- **Faster batching**: On `n_jobs=1`, mpire is not used to prevent overheads. on `n_jobs>=2` batch are process with group of 2 per process. 

### Changed

- **Fault-Tolerant Batch Processing**: In batch mode, if a task fails, `chunklet` will now stop processing and return the results of the tasks that completed successfully, preventing wasted work.
- **_get_overlap_clauses Logic:** Simplified the logic for calculating overlap clauses by filtering empty clauses and improving the capitalization check.
- **Improved fallback splitter:** Used `p{Lu}`, `p{Ll}` in `regex_splitter.py` to identify and handle abbreviations and acronyms more accurately across different languages.                
- **Token Counter Error Handling:** Enhanced robustness by introducing a helper method to safely count tokens and handle potential errors from user-provided token counters. On error, operation is aborted.
- **LRU Cache Optimization:** - Made caching mechanism to be internal and subtle and increased `lru_cache` maxsize from 25 to 256 for improved caching performance.
- **`preview_sentences` Enhanced Output:** The `preview_sentences` function now returns a tuple containing the list of sentences and any warnings encountered during processing, allowing for better insight into potential issues.
  
### Fixed

- **Critical Bug Fixes:** Addressed an `IndexError` in overlap calculation and other bugs.


## [1.2.0] - 2025-08-19

### Added

- **Custom Tokenizer Command:** Introduced a `--tokenizer-command` CLI argument to allow users to define a custom shell command for token counting.
- **Input Validation:** Enforced a minimum value of 1 for `max_sentences` and 10 for `max_tokens`. Overlap percentage is cap at maximum to 75.
  
### Changed

- **Parallel Processing Implementation:** Replaced `concurrent.futures.ThreadPoolExecutor` with `mpire` for batch processing, leveraging true multiprocessing for improved performance.
- **Fallback Splitter Enhancement:** Improved the fallback splitter logic  to split more logically and handle more edge cases. That ensure about 18.2 % more accuracy.
- **Language Detection Refinement:** detect_text_language now internally trims the ranked results to the top 10 candidates and uses a more stable normalization method, improving accuracy and reliability for ambiguous or short texts.
- **Simplified & Smarter Grouping Logic**: Simplified the grouping logic by eliminating unnecessary steps. The algorithm now split sentence further into clauses to ensure more logical overlap calculation and balanced groupings. The original formatting of the text is prioritized.
- **Default Overlap Percentage:** Increased the default `overlap_percent` from 10% to 20% for `chunk`, `_chunk`, and `_chunk_cached` methods to ensure consistency.
- **Regex Pattern Construction:** Replaced string concatenation with f-strings for creating regex patterns to improve readability and maintainability.
- **Refactoring** Refactored some logics to be more concise in the codebase.
- **Documentation:** Improved code clarity by enhancing docstrings and adding more comments throughout the codebase. Updated the `README.md` with a new table of contents, revised examples, and other improvements.
- **Enhanced Verbosity:** Emits a higher number of logs when `verbose` is set to true to improve traceability.
- **Aggregated Logging:** Warnings from parallel processing runs are now aggregated and displayed with a repetition count for better readability.
- **Testing:** Improved the test suite by prioritizing quality over quantity, resulting in more robust and meaningful tests.

### Removed

- **Invalid Import:** Removed an erroneous import of `simple_token_counter` in `cli.py` that was causing an `ImportError`.
- **Unused Parameter:** Deleted the unused `verbose` parameter from the `batch_chunk` method in `core.py`.
- **Unused File:** Deleted the `presets.py_` file, which was no longer needed.
- **Unused Import:** Removed an unused `import sys` statement.

### Fixed

- **Logo Rendering:** Corrected issues with the display of the project logo.
- **Clause Splitting:** Rewrote the clause detection pattern to ensure more accurate and reliable splitting of sentences.

---

## [1.1.0] - 2025-08-13

### Changed

- **Primary sentence splitter replaced:** Replaced `sentsplit` with `pysbd` for improved sentence boundary detection.
- **Language Detection Engine:** Migrated from `langid` to `py3langid` due to significant performance improvements (~40× faster in benchmarks) while maintaining identical accuracy and confidence scores. This change greatly reduces classification latency in multilingual processing workflows.
- **Language Support:** Updated language support details in `core.py` and `README.md` to reflect `pysbd` and `sentence-splitter` capabilities.
- **CLI Refactoring:** Moved CLI logic from `core.py` to a separate `cli.py` file.
- **Documentation:** Added comprehensive docstrings and comments to `core.py` for improved clarity and maintainability.
- **README Updates:** Updated version numbers, badges, and language support sections in `README.md`.
- **Performance Optimization:** Replaced `mpire.WorkerPool` with `concurrent.futures.ThreadPoolExecutor` for parallel batch processing to reduce overhead on small to medium-sized batches.
- **Chunk Token Counter:** Added support in `chunk` for overriding the token counter set during initialization if a different one is provided.

### Documentation

- **README Update:** Embedded Mermaid flow diagram for internal workflow visualization.
- **README Update:** Added a logo display with responsive HTML, custom sizing (300px), and accompanying "chunklet" text.


## [1.0.4.post4] - 2025-07-25

### Added

- **CLI Mode:** Implemented a command-line interface using `argparse` for direct execution of chunking operations.
- **CLI Entry Point:** Added `[project.scripts]` entry point in `pyproject.toml` to enable running `chunklet` directly from the command line.

### Changed

- **Default Chunking Mode:** Changed the default `mode` in `chunk` and `batch_chunk` methods from `hybrid` to `sentence`.
- **Author Information:** Updated author name to "Speedyk_005" in `src/chunklet/__init__.py`, `README.md`, and `pyproject.toml`.
- **GitHub URLs:** Updated `Homepage`, `Repository`, and `Issues` URLs in `pyproject.toml` to reflect the new GitHub username.
- **README Updates:** Marked CLI feature as checked and rephrased "Named chunking presets" in `README.md`.

---

## [1.0.4] - 2025-07-25

### Added

- **License File:** Added the MIT License file (`LICENSE`) to the project.
- **Batch Chunking Test:** Introduced `test_batch_chunk_method` to verify the functionality of the `batch_chunk` method, including its parallel processing.

### Changed

- **Clause-Level Overlap (Milestone):** Clauses are determined via punctuation triggers like (`; , ) ] ’ ” —`). 
  Overlap is now performed at the **clause level**, not just on sentences. 
  This ensures smoother, more context-rich chunk transitions
- **Chunking logic Refactor:** Lots of methods have be modularized, Refactored, optimised.
- **Test Assertions:** Adjusted tests to match the improved clause overlap logic.
- **Refined documentatios:** Documentations and comments are refined.

### Fixed

- **Docstring Redundancy:** Removed redundant module-level docstring from `src/chunklet/core.py`.
- **Token Counter Handling:** Fixed incorrect propagation of `token_counter` in `batch_chunk`, ensuring consistent behavior during multiprocessing.
- **Detected flaws:** Lots of bugs were fixed 

---

## [1.0.2] - 2025-07-23

### Added

- **New Caching Test:** Introduced `test_chunklet_cache` to validate chunk caching behavior.
- **Readme Improvements:** Better formatting, emoji-safe layout, usage examples, and tokenizer documentation.
- **Pytest Config:** Added `[tool.pytest.ini_options]` in `pyproject.toml` to support test discovery without modifying `PYTHONPATH`.
- **Warning Suppression:** Filters added to hide known deprecation warnings.
- **Setup Tools Integration:** Full `pyproject.toml` with editable install, metadata, and dev dependencies.

### Changed

- **Token Counter Injection:** `Chunklet` now takes the `token_counter` function in the constructor, simplifying reuse.
- **Fallback Splitter:** Improved formatting for low-resource language cases.

### Removed

- **PEP 639 Compliance:** Removed deprecated `License :: OSI Approved` classifier.

### Fixed

- **UTF-8 DecodeError Fix:** Resolved encoding errors during editable install.
- **Token Counter Propagation:** Corrected inconsistent usage across batch and core chunk methods.

---

## [1.0.1] - 2025-07-23

### Added

- **Unit Tests:** Full coverage for sentence, token, and hybrid modes.
- **Multilingual Testing:** English, French, Spanish, and German tests with auto-detection.

### Changed

- **Core Overlap Logic:** Improved overlap accuracy with better chunk boundary handling.
- **Test Structure:** Sample inputs grouped and reused across test cases.

### Fixed

- **Sentence Boundary Handling:** Better handling of acronyms and edge punctuation.
- **Overlap Verification:** Subsequence checks instead of naive boundary comparison.

---

## [1.0.0] - 2025-07-22

### Added

- **Initial Project Setup:** Core files, structure, and package skeleton under `src/`.
- **Multilingual Splitters:** Integrated `sentsplit` and `sentence_splitter` with auto language detection.
- **Chunking Modes:** Sentence, token, and hybrid support.
- **Configurable Overlap:** Added `overlap_fraction` for contextual continuity.
- **Parallel Processing:** Integrated `mpire` for fast batch chunking.
- **Caching:** Added LRU caching for chunk operations.
- **Regex Split Fallback:** Regex-based splitter for unsupported languages.
- **Verbose Warnings:** Logged low-confidence language detection.
