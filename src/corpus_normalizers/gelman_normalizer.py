import os
import shutil

from src.corpus_normalizers.child_subdir_normalizer import extract_age, modify_cha_file

CORPUS_NAME = "Gelman"


def process_directory(source_dir, target_dir):
    """Groups Gelman sessions by study-prefixed participant id from the file stem.

    The same numeric stem appears across studies for different children, so the
    child folder is ``{study}_{stem}``. Nested task folders (1998-Books) become
    the output file name; flat study files keep their stem name.
    """
    os.makedirs(target_dir, exist_ok=True)

    for study in sorted(os.listdir(source_dir)):
        study_path = os.path.join(source_dir, study)
        if not os.path.isdir(study_path):
            continue

        for dirpath, _dirnames, filenames in os.walk(study_path):
            for file_name in sorted(filenames):
                if not file_name.endswith(".cha"):
                    continue

                stem = os.path.splitext(file_name)[0]
                child_name = f"{study}_{stem}"
                child_dir = os.path.join(target_dir, child_name)
                os.makedirs(child_dir, exist_ok=True)

                rel_parent = os.path.relpath(dirpath, study_path)
                if rel_parent == ".":
                    out_name = file_name
                else:
                    out_name = f"{rel_parent.replace(os.sep, '_')}.cha"

                source_file = os.path.join(dirpath, file_name)
                target_file = os.path.join(child_dir, out_name)
                shutil.copy2(source_file, target_file)

                age = extract_age(source_file, CORPUS_NAME)
                if age:
                    modify_cha_file(target_file, child_name, age)

                print(f"Copied and modified {source_file} to {target_file}")
