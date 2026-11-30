from src.corpus_normalizers.normalization_engine import (
    bloom_extract_age as extract_age,
    normalize_corpus,
)

CORPUS_NAME = "Bloom"


def process_directory(source_dir, target_dir):
    normalize_corpus(CORPUS_NAME, source_dir, target_dir)
