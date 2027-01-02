"""Existing pipeline steps, called with paths resolved from the project root."""

import os

from src.analysis.shared_preconditions import inspect_processed_corpora
from src.corpus_initialization import DEFAULT_OUTPUT_ROOT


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
