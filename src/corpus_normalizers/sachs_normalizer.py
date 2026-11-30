from src.corpus_normalizers.normalizer import normalize, read_age

CHILD_NAME = "Naomi"
CORPUS_NAME = "Sachs"


def extract_age(file_path):
    return read_age(CORPUS_NAME, file_path)


def process_directory(source_dir, target_dir):
    normalize(CORPUS_NAME, source_dir, target_dir)
