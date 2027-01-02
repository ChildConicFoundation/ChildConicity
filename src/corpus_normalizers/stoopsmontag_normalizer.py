import os
import shutil

from src.corpus_normalizers.child_subdir_normalizer import extract_age, modify_cha_file

CORPUS_NAME = "StoopsMontag"


def process_directory(source_dir, target_dir):
    """Groups StoopsMontag book sessions under each visit folder.

    Visits contain New/Owned condition folders whose book stems can collide, so
    output files are ``{condition}_{stem}.cha``. CHI ages are empty, so
    transcripts stay unstamped when extract_age finds nothing.
    """
    os.makedirs(target_dir, exist_ok=True)

    for visit in sorted(os.listdir(source_dir)):
        visit_path = os.path.join(source_dir, visit)
        if not os.path.isdir(visit_path):
            continue

        child_dir = os.path.join(target_dir, visit)
        os.makedirs(child_dir, exist_ok=True)

        for condition in sorted(os.listdir(visit_path)):
            condition_path = os.path.join(visit_path, condition)
            if not os.path.isdir(condition_path):
                continue

            for file_name in sorted(os.listdir(condition_path)):
                if not file_name.endswith(".cha"):
                    continue

                source_file = os.path.join(condition_path, file_name)
                target_file = os.path.join(child_dir, f"{condition}_{file_name}")
                shutil.copy2(source_file, target_file)

                age = extract_age(source_file, CORPUS_NAME)
                if age:
                    modify_cha_file(target_file, visit, age)

                print(f"Copied and modified {source_file} to {target_file}")
