import os
import shutil

from src.corpus_normalizers.child_subdir_normalizer import extract_age, modify_cha_file

CORPUS_NAME = "Sprott"


def process_directory(source_dir, target_dir):
    """Copies flat Sprott group sessions into one folder per activity stem.

    Many Child speakers carry ages on their own codes; there is no CHI line,
    so transcripts stay unstamped when extract_age finds nothing.
    """
    os.makedirs(target_dir, exist_ok=True)

    for file_name in sorted(os.listdir(source_dir)):
        if not file_name.endswith(".cha"):
            continue

        child_name = os.path.splitext(file_name)[0]
        child_dir = os.path.join(target_dir, child_name)
        os.makedirs(child_dir, exist_ok=True)

        source_file = os.path.join(source_dir, file_name)
        target_file = os.path.join(child_dir, file_name)
        shutil.copy2(source_file, target_file)

        age = extract_age(source_file, CORPUS_NAME)
        if age:
            modify_cha_file(target_file, child_name, age)

        print(f"Copied and modified {source_file} to {target_file}")
