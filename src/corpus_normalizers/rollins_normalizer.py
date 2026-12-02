import os
import re
import shutil

from src.corpus_normalizers.child_subdir_normalizer import extract_age, modify_cha_file

CORPUS_NAME = "Rollins"
_STEM = re.compile(r"^([a-z]+)(\d+)([a-z]?)$")


def _months_age(months_text):
    months = int(months_text)
    return f"{months // 12} years {months % 12:02d} months 00 days"


def process_directory(source_dir, target_dir):
    """Groups Rollins sessions by letter id; age comes from the month suffix.

    Files are named ``{child}{months}[part].cha`` at the corpus root. CHI @ID
    ages are usually empty, so the month digits date the transcript. An
    optional trailing letter keeps split sessions distinct (``jw12a``/``jw12b``).
    """
    os.makedirs(target_dir, exist_ok=True)

    for file_name in sorted(os.listdir(source_dir)):
        if not file_name.endswith(".cha"):
            continue

        stem = os.path.splitext(file_name)[0]
        match = _STEM.match(stem)
        if match is None:
            continue

        child_name, months_text, part = match.groups()
        child_dir = os.path.join(target_dir, child_name)
        os.makedirs(child_dir, exist_ok=True)

        source_file = os.path.join(source_dir, file_name)
        target_file = os.path.join(child_dir, f"{months_text}{part}.cha")
        shutil.copy2(source_file, target_file)

        age = extract_age(source_file, CORPUS_NAME) or _months_age(months_text)
        modify_cha_file(target_file, child_name, age)

        print(f"Copied and modified {source_file} to {target_file}")
