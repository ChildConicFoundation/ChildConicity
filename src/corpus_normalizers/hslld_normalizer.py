from src.corpus_normalizers.normalizer import (
    _hslld_age as extract_age,
    _hslld_child_name as extract_child_name,
    _hslld_has_target_child as has_target_child,
    normalize,
)

CORPUS_NAME = "HSLLD"


def process_directory(source_dir, target_dir):
    normalize(CORPUS_NAME, source_dir, target_dir)
