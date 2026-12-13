import os
import re
import shutil

from src.corpus_normalizers.child_subdir_normalizer import extract_age, modify_cha_file

CORPUS_NAME = "EHS"
_FOLDER_MONTHS = re.compile(r"^(\d+)")


def _folder_age(age_folder):
    match = _FOLDER_MONTHS.match(age_folder)
    if match is None:
        return None
    months = int(match.group(1))
    return f"{months // 12} years {months % 12:02d} months 00 days"


def process_directory(source_dir, target_dir):
    """Groups condition-folder sessions by child id from the file stem."""
    os.makedirs(target_dir, exist_ok=True)

    for age_folder in sorted(os.listdir(source_dir)):
        age_path = os.path.join(source_dir, age_folder)
        if not os.path.isdir(age_path):
            continue

        folder_age = _folder_age(age_folder)

        for file_name in sorted(os.listdir(age_path)):
            if not file_name.endswith(".cha"):
                continue

            child_name = os.path.splitext(file_name)[0]
            child_dir = os.path.join(target_dir, child_name)
            os.makedirs(child_dir, exist_ok=True)

            source_file = os.path.join(age_path, file_name)
            target_file = os.path.join(child_dir, f"{age_folder}.cha")
            shutil.copy2(source_file, target_file)

            age = extract_age(source_file, CORPUS_NAME) or folder_age
            if age:
                modify_cha_file(target_file, child_name, age)

            print(f"Copied and modified {source_file} to {target_file}")
