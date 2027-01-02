from src.corpus_normalizers.child_subdir_normalizer import (
    extract_age as _extract_age,
    process_single_child_directory,
)

CHILD_NAME = "Trevor"
CORPUS_NAME = "Demetras1"


def extract_age(file_path):
    return _extract_age(file_path, CORPUS_NAME)


def process_directory(source_dir, target_dir):
    process_single_child_directory(source_dir, target_dir, CORPUS_NAME, CHILD_NAME)
