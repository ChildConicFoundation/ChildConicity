import os
import shutil

from src.corpus_normalizers.child_subdir_normalizer import extract_age, modify_cha_file

CORPUS_NAME = "Bernstein"
SECTIONS = ("Children", "Interview")


def process_directory(source_dir, target_dir):
    """Copies Children and Interview sessions into one folder per child."""
    os.makedirs(target_dir, exist_ok=True)

    for section in SECTIONS:
        section_dir = os.path.join(source_dir, section)
        if not os.path.isdir(section_dir):
            continue

        for child_name in sorted(os.listdir(section_dir)):
            child_source = os.path.join(section_dir, child_name)
            if not os.path.isdir(child_source):
                continue

            child_target = os.path.join(target_dir, child_name)
            os.makedirs(child_target, exist_ok=True)

            for file_name in sorted(os.listdir(child_source)):
                if not file_name.endswith(".cha"):
                    continue

                source_file = os.path.join(child_source, file_name)
                target_file = os.path.join(child_target, file_name)
                shutil.copy2(source_file, target_file)

                age = extract_age(source_file, CORPUS_NAME)
                if age:
                    modify_cha_file(target_file, child_name, age)

                print(f"Copied and modified {source_file} to {target_file}")
