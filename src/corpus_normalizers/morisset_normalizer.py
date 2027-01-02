import os
import shutil

from src.corpus_normalizers.child_subdir_normalizer import extract_age, modify_cha_file

CORPUS_NAME = "Morisset"


def process_directory(source_dir, target_dir):
    """Groups Morisset sessions by child id from the file stem.

    Site folders (Seattle, Topeka, UCLA) become the output file name.
    """
    os.makedirs(target_dir, exist_ok=True)

    for site in sorted(os.listdir(source_dir)):
        site_path = os.path.join(source_dir, site)
        if not os.path.isdir(site_path):
            continue

        for file_name in sorted(os.listdir(site_path)):
            if not file_name.endswith(".cha"):
                continue

            child_name = os.path.splitext(file_name)[0]
            child_dir = os.path.join(target_dir, child_name)
            os.makedirs(child_dir, exist_ok=True)

            source_file = os.path.join(site_path, file_name)
            target_file = os.path.join(child_dir, f"{site}.cha")
            shutil.copy2(source_file, target_file)

            age = extract_age(source_file, CORPUS_NAME)
            if age:
                modify_cha_file(target_file, child_name, age)

            print(f"Copied and modified {source_file} to {target_file}")
