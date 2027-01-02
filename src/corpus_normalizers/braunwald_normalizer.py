from src.corpus_normalizers.child_subdir_normalizer import (
    extract_age as _extract_age,
    process_single_child_directory,
)

CHILD_NAME = "Laura"
CORPUS_NAME = "Braunwald"
DIARY_FOLDER = "0diary"


def extract_age(file_path):
    return _extract_age(file_path, CORPUS_NAME)


def process_directory(source_dir, target_dir):
    """Copies root sessions and 0diary entries into Laura's folder."""
    process_single_child_directory(
        source_dir,
        target_dir,
        CORPUS_NAME,
        CHILD_NAME,
        prefixed_subdirs=(DIARY_FOLDER,),
    )
