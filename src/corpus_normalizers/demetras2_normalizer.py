import os
import shutil

from src.corpus_normalizers.child_subdir_normalizer import extract_age, modify_cha_file

CORPUS_NAME = "Demetras2"


def process_directory(source_dir, target_dir):
    """Copies father/mother sessions into one folder per child with a parent prefix."""
    os.makedirs(target_dir, exist_ok=True)

    for child_name in sorted(os.listdir(source_dir)):
        child_source = os.path.join(source_dir, child_name)
        if not os.path.isdir(child_source):
            continue

        child_target = os.path.join(target_dir, child_name)
        os.makedirs(child_target, exist_ok=True)

        for dirpath, _, filenames in os.walk(child_source):
            rel = os.path.relpath(dirpath, child_source)
            prefix = "" if rel == "." else f"{rel.replace(os.sep, '_')}_"

            for file_name in sorted(filenames):
                if not file_name.endswith(".cha"):
                    continue

                source_file = os.path.join(dirpath, file_name)
                target_file = os.path.join(child_target, f"{prefix}{file_name}")
                shutil.copy2(source_file, target_file)

                age = extract_age(source_file, CORPUS_NAME)
                if age:
                    modify_cha_file(target_file, child_name, age)

                print(f"Copied and modified {source_file} to {target_file}")
