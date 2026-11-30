from src.corpus_normalizers.normalizer import child_name, normalize, read_age

CORPUS_NAME = "Bates"


def _child_name(stem):
    return child_name(CORPUS_NAME, stem)


def extract_age(file_path):
    return read_age(CORPUS_NAME, file_path)


def process_directory(source_dir, target_dir):
    normalize(CORPUS_NAME, source_dir, target_dir)
