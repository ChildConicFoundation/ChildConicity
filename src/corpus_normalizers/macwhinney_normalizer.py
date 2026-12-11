from src.corpus_normalizers.child_subdir_normalizer import (
    extract_age as _extract_age,
    process_single_child_directory,
)

CHILD_NAME = "Ross"
CORPUS_NAME = "MacWhinney"
ASR_FOLDERS = ("0older-ASR", "0young-ASR")


def extract_age(file_path):
    return _extract_age(file_path, CORPUS_NAME)


def process_directory(source_dir, target_dir):
    """Copies root sessions and ASR folders into Ross's folder."""
    process_single_child_directory(
        source_dir,
        target_dir,
        CORPUS_NAME,
        CHILD_NAME,
        prefixed_subdirs=ASR_FOLDERS,
    )
