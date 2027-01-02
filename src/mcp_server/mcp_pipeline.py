"""Existing pipeline steps, called with paths resolved from the project root."""

import io
import os
import sys
from contextlib import redirect_stdout

from src.analysis.shared_preconditions import (
    inspect_processed_corpora,
    missing_selected_corpora,
    rated_source_ready,
    ratings_file_ready,
)
from src.cli.download_corpora import (
    resolve_talkbank_credentials,
    run as run_corpora_download,
)
from src.cli.download_iconicity_ratings import (
    DEFAULT_OUTPUT_PATH as DEFAULT_RATINGS_PATH,
    download_iconicity_ratings as run_ratings_download,
)
from src.corpus_initialization import (
    DEFAULT_OUTPUT_ROOT,
    DEFAULT_SOURCE_ROOT,
    CorpusInitializer,
)
from src.gui.services import DEFAULT_RATED_OUTPUT_DIR, DEFAULT_TYPES_OUTPUT_DIR
from src.gui_analysis_runner import main as run_analysis


class _RecordedOutput(io.StringIO):
    """Keeps a copy of what is printed while still passing it on."""

    def __init__(self, stream):
        super().__init__()
        self._stream = stream

    def write(self, text):
        self._stream.write(text)
        return super().write(text)


def _resolve_root(project_root):
    root = os.path.abspath(project_root)
    if not os.path.isdir(root):
        raise FileNotFoundError(f"Project root not found: {root}")
    return root


def list_corpora(project_root="."):
    processed_root = os.path.join(_resolve_root(project_root), DEFAULT_OUTPUT_ROOT)
    status = inspect_processed_corpora(processed_root)
    if not status["exists"]:
        raise FileNotFoundError(f"Processed corpora folder not found: {processed_root}")
    return {"processed_root": processed_root, "corpora": status["corpora"]}


def download_iconicity_ratings(project_root=".", force=False):
    path = os.path.join(_resolve_root(project_root), DEFAULT_RATINGS_PATH)
    downloaded = run_ratings_download(output_path=path, force=force)
    return {"path": path, "downloaded": downloaded}


def download_corpora(project_root=".", corpora=None, force=False):
    output_dir = os.path.join(_resolve_root(project_root), DEFAULT_SOURCE_ROOT)
    email, password = resolve_talkbank_credentials()
    output = _RecordedOutput(sys.stdout)
    with redirect_stdout(output):
        not_downloaded = run_corpora_download(
            email=email,
            password=password,
            corpora_filter=corpora,
            output_dir=output_dir,
            force=force,
        )
    # A rejected login is only printed: the downloader still returns an empty
    # list, which is also what it returns when every corpus was downloaded.
    for line in output.getvalue().splitlines():
        if line.startswith("ERROR: "):
            raise PermissionError(line.removeprefix("ERROR: "))
    return {"output_dir": output_dir, "not_downloaded": not_downloaded}


def normalize_corpora(project_root="."):
    root = _resolve_root(project_root)
    source_root = os.path.join(root, DEFAULT_SOURCE_ROOT)
    if not os.path.isdir(source_root):
        raise FileNotFoundError(f"Original corpora folder not found: {source_root}")
    CorpusInitializer(
        source_root=source_root,
        output_root=os.path.join(root, DEFAULT_OUTPUT_ROOT),
    ).initialize_all()
    return list_corpora(root)


def analyze_types(project_root=".", corpora=None, categories=None):
    root = _resolve_root(project_root)
    processed = list_corpora(root)
    processed_root = processed["processed_root"]
    if not processed["corpora"]:
        raise FileNotFoundError(f"No processed corpora in {processed_root}")
    missing = missing_selected_corpora(
        processed_root, corpora or [], processed["corpora"]
    )
    if missing:
        raise ValueError(f"Corpora not in {processed_root}: {', '.join(missing)}")

    return _run_analysis(
        root,
        "types",
        processed_root,
        DEFAULT_TYPES_OUTPUT_DIR,
        *(f"--corpus={name}" for name in corpora or []),
        *(f"--category={name}" for name in categories or []),
    )


def export_rated(project_root="."):
    root = _resolve_root(project_root)
    ratings_path = os.path.join(root, DEFAULT_RATINGS_PATH)
    if not ratings_file_ready(ratings_path):
        raise FileNotFoundError(f"Iconicity ratings not found: {ratings_path}")
    source_dir = os.path.join(root, DEFAULT_TYPES_OUTPUT_DIR)
    if not rated_source_ready(source_dir):
        raise FileNotFoundError(f"No types export with WordCount data in {source_dir}")

    return _run_analysis(
        root,
        "rated",
        source_dir,
        DEFAULT_RATED_OUTPUT_DIR,
        f"--iconicity-csv={ratings_path}",
    )


def _run_analysis(root, mode, source_dir, output_name, *options):
    """Use the CLI runner, which lists every generated file in its result JSON."""
    output_dir = os.path.join(root, output_name)
    result_file = os.path.join(root, f"{mode}_result.json")
    run_analysis(
        [
            mode,
            f"--processed-root={source_dir}",
            f"--output-dir={output_dir}",
            f"--result-file={result_file}",
            *options,
        ]
    )
    return {"output_dir": output_dir, "result_file": result_file}
