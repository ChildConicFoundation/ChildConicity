"""Existing pipeline steps, called with paths resolved from the project root."""

import io
import os
import sys
from contextlib import redirect_stdout

from src.analysis.shared_preconditions import inspect_processed_corpora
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
