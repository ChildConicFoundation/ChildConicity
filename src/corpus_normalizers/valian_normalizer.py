import os
import re
import shutil

from src.corpus_normalizers.child_subdir_normalizer import extract_age, modify_cha_file

CORPUS_NAME = "Valian"
_STEM = re.compile(r"^(\d+)([a-z]+)$")


def process_directory(source_dir, target_dir):
    """Groups Valian sessions by child id, naming files by session letter.

    Stems are ``{child}{part}`` (for example ``01a``, ``10c``).
    """
    os.makedirs(target_dir, exist_ok=True)

    for file_name in sorted(os.listdir(source_dir)):
        if not file_name.endswith(".cha"):
            continue

        stem = os.path.splitext(file_name)[0]
        match = _STEM.match(stem)
        if match is None:
            continue

        child_name, part = match.groups()
        child_dir = os.path.join(target_dir, child_name)
        os.makedirs(child_dir, exist_ok=True)

        source_file = os.path.join(source_dir, file_name)
        target_file = os.path.join(child_dir, f"{part}.cha")
        shutil.copy2(source_file, target_file)

        age = extract_age(source_file, CORPUS_NAME)
        if age:
            modify_cha_file(target_file, child_name, age)

        print(f"Copied and modified {source_file} to {target_file}")
