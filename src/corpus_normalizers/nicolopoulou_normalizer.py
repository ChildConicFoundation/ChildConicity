import os
import shutil

from src.corpus_normalizers.child_subdir_normalizer import extract_age, modify_cha_file

CORPUS_NAME = "Nicolopoulou"


def process_directory(source_dir, target_dir):
    """Groups Nicolopoulou sessions by child id from the file stem.

    Study folders (MP93, MP94, MP99) become the output file name. Stems are
    unique across studies even when short name tokens repeat.
    """
    os.makedirs(target_dir, exist_ok=True)

    for study in sorted(os.listdir(source_dir)):
        study_path = os.path.join(source_dir, study)
        if not os.path.isdir(study_path):
            continue

        for file_name in sorted(os.listdir(study_path)):
            if not file_name.endswith(".cha"):
                continue

            child_name = os.path.splitext(file_name)[0]
            child_dir = os.path.join(target_dir, child_name)
            os.makedirs(child_dir, exist_ok=True)

            source_file = os.path.join(study_path, file_name)
            target_file = os.path.join(child_dir, f"{study}.cha")
            shutil.copy2(source_file, target_file)

            age = extract_age(source_file, CORPUS_NAME)
            if age:
                modify_cha_file(target_file, child_name, age)

            print(f"Copied and modified {source_file} to {target_file}")
