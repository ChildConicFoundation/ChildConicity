import os
import shutil

from src.corpus_normalizers.child_subdir_normalizer import extract_age, modify_cha_file

CORPUS_NAME = "VanHouten"


def process_directory(source_dir, target_dir):
    """Groups VanHouten sessions by child surname from the file stem.

    Layout is ``{Twos|Threes}/{freeplay|teaching|lunch}/{name}{f|t|l}.cha``.
    The trailing letter matches the condition; age-group + condition name the
    output file so Twos/Threes visits do not collide.
    """
    os.makedirs(target_dir, exist_ok=True)

    for age_group in sorted(os.listdir(source_dir)):
        age_path = os.path.join(source_dir, age_group)
        if not os.path.isdir(age_path):
            continue

        for condition in sorted(os.listdir(age_path)):
            condition_path = os.path.join(age_path, condition)
            if not os.path.isdir(condition_path):
                continue

            for file_name in sorted(os.listdir(condition_path)):
                if not file_name.endswith(".cha"):
                    continue

                stem = os.path.splitext(file_name)[0]
                child_name = stem[:-1] if stem else stem
                child_dir = os.path.join(target_dir, child_name)
                os.makedirs(child_dir, exist_ok=True)

                source_file = os.path.join(condition_path, file_name)
                target_file = os.path.join(
                    child_dir, f"{age_group}_{condition}.cha"
                )
                shutil.copy2(source_file, target_file)

                age = extract_age(source_file, CORPUS_NAME)
                if age:
                    modify_cha_file(target_file, child_name, age)

                print(f"Copied and modified {source_file} to {target_file}")
