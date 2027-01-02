import os

from src.corpus_normalizers.child_subdir_normalizer import (
    extract_age as _extract_age,
    process_single_child_directory,
)

CHILD_NAME = "Jacob"
CORPUS_NAME = "Menn"


def extract_age(file_path):
    return _extract_age(file_path, CORPUS_NAME)


def process_directory(source_dir, target_dir):
    """Copies flat CHAT sessions into Jacob's folder; Phon is ignored."""
    process_single_child_directory(
        os.path.join(source_dir, "CHAT"),
        target_dir,
        CORPUS_NAME,
        CHILD_NAME,
    )
