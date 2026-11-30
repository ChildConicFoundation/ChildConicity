from src.corpus_normalizers.normalizer import normalize

CORPUS_NAME = "Brown"


def process_directory(source_dir, target_dir):
    normalize(CORPUS_NAME, source_dir, target_dir)
