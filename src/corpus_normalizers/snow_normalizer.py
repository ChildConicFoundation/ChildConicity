from src.corpus_normalizers.child_subdir_normalizer import (
    extract_age as _extract_age,
    process_single_child_directory,
)

CHILD_NAME = "Nathaniel"
CORPUS_NAME = "Snow"


def extract_age(file_path):
    return _extract_age(file_path, CORPUS_NAME)


def process_directory(source_dir, target_dir):
    """Copies flat Nathaniel Snow sessions into one child folder.

    A few ASR/participant-only files have no CHI age and stay unstamped.
    """
    process_single_child_directory(source_dir, target_dir, CORPUS_NAME, CHILD_NAME)
