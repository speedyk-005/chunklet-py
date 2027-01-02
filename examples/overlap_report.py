"""Compare the size of a document at three sentence overlap settings.

In a Python 3.11+ virtual environment, run from the repository root.
    pip install chunklet-py==3.0.1
    python examples/overlap_report.py compare samples/sample_text.txt

Expect three rows. The zero-overlap row adds zero bytes. Measure the text
you would send for embedding, excluding metadata and request framing.
For your own run, substitute an approved public UTF-8 document.
Token counts and embedding prices depend on the model.

Keep small comparisons inline. For a slow comparison on one machine,
optionally save the input with First Worker and pick it up in another
process. In Bash, generate a fresh private queue package and replace
its demo calculation with this file.
    pip install --no-deps 'https://github.com/primitivesystemsdev/examples/releases/download/python-worker-e1844525/primitive_fastapi_forecast_demo-0.0.13-py3-none-any.whl#sha256=61d8450cb689f45f111d166f6af15e0866cffdbed8e57ef996a194d2d2c39147'
    mkdir -m 700 trial && cd trial && primitive-forecast-init --app-jobs report_jobs && cp ../examples/overlap_report.py report_jobs/calculation.py

After setup succeeds, the following command saves the document in SQLite.
    python -m report_jobs.calculation save ../samples/sample_text.txt

Lost the reply? Keep the original folder, code, file and dependencies.
Check before doing anything else. Only run pending work with no active worker.
    python -m report_jobs.calculation check
    python -m report_jobs.calculation work ../samples/sample_text.txt
    python -m report_jobs.calculation check

Expect pending, then succeeded with the same rows as the inline comparison.
Use a fresh private copy for each new request.
"""

import argparse
import json
from pathlib import Path


def calculate(batch):
    """Measure the total UTF-8 payload for each overlap setting."""
    from chunklet import DocumentChunker

    rows = []
    for percent in (0, 25, 50):
        chunker = DocumentChunker(lang="en", max_sentences=4, overlap_percent=percent)
        chunks = chunker.chunk_text(batch["text"])
        size = sum(len(chunk.content.encode("utf-8")) for chunk in chunks)
        rows.append(
            {
                "overlap_percent": percent,
                "chunks": len(chunks),
                "bytes": size,
                "extra_bytes": size - rows[0]["bytes"] if rows else 0,
            }
        )
    return {"rows": rows}


def main():
    """Run directly or use the generated worker with one fixed local request."""
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("compare", "save", "check", "work"))
    parser.add_argument("file", type=Path, nargs="?")
    args = parser.parse_args()
    if args.action != "check":
        if not args.file:
            parser.error("Choose a UTF-8 text file.")
        with args.file.open("rb") as source:
            data = source.read(65537)
        if len(data) > 65536 or not data.strip():
            parser.error("Choose a nonempty file up to 64 KiB.")
        batch = {"text": data.decode("utf-8")}
        if args.action == "compare":
            print(json.dumps(calculate(batch), indent=2))
            return
        if len(json.dumps(batch)) > 65536:
            parser.error("Choose a smaller document. The JSON must fit in 64 KiB.")

    if not __package__:
        parser.error("Use the generated report_jobs module for saved runs.")
    from .jobs import Conflict, Jobs

    jobs = Jobs(Path(__file__).resolve().with_name("overlap.sqlite"))
    owner, key = 1, "overlap"
    if args.action == "save":
        try:
            jobs.init()
        except FileExistsError:
            parser.error("Queue already exists. Check the original request.")
        jobs.submit(owner, key, batch)
    elif not jobs.path.is_file():
        parser.error("Return to the original queue directory.")
    elif args.action == "work":
        try:
            jobs.work_approved(owner, key, jobs.revision, batch)
        except Conflict:
            parser.error("Stop and check the original file and calculation.")
    receipt = jobs.read(owner, key)
    if receipt is None:
        parser.error("No receipt found. Check the original queue.")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
