from src.corpus_normalizers.normalization_engine import (
    bates_child_name as _child_name,
    bates_extract_age as extract_age,
    normalize_corpus,
)

CORPUS_NAME = "Bates"


def process_directory(source_dir, target_dir):
    normalize_corpus(CORPUS_NAME, source_dir, target_dir)
