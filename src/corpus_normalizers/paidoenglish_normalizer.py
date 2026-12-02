import os

from src.corpus_normalizers.child_subdir_normalizer import (
    extract_age as _extract_age,
    process_directory as _process_directory,
)

CORPUS_NAME = "PaidoEnglish"


def extract_age(file_path):
    return _extract_age(file_path, CORPUS_NAME)


def process_directory(source_dir, target_dir):
    return _process_directory(os.path.join(source_dir, "CHAT"), target_dir, CORPUS_NAME)
