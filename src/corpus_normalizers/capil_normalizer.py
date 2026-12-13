import os
import re
import shutil

from src.corpus_normalizers.child_subdir_normalizer import extract_age, modify_cha_file

CORPUS_NAME = "CAPIL"
SECTIONS = ("child", "adult")
_SPEAKER_ID = re.compile(r"^(\d+)-")


def _folder_name(section, file_name):
    match = _SPEAKER_ID.match(file_name)
    speaker_id = match.group(1) if match else os.path.splitext(file_name)[0]
    return f"{section}_{speaker_id}"


def _retarget_spk_as_chi(content):
    """CAPIL labels the sole speaker as SPK; the pipeline expects CHI."""
    content = content.replace("SPK Speaker", "CHI Target_Child")
    content = content.replace(f"|{CORPUS_NAME}|SPK|", f"|{CORPUS_NAME}|CHI|")
    content = content.replace("|Speaker|", "|Target_Child|")
    content = content.replace("*SPK:", "*CHI:")
    return content


def process_directory(source_dir, target_dir):
    """Copies child and adult sessions into section-prefixed speaker folders."""
    os.makedirs(target_dir, exist_ok=True)

    for section in SECTIONS:
        section_dir = os.path.join(source_dir, section)
        if not os.path.isdir(section_dir):
            continue

        for file_name in sorted(os.listdir(section_dir)):
            if not file_name.endswith(".cha"):
                continue

            source_file = os.path.join(section_dir, file_name)
            child_name = _folder_name(section, file_name)
            child_dir = os.path.join(target_dir, child_name)
            os.makedirs(child_dir, exist_ok=True)
            target_file = os.path.join(child_dir, file_name)

            if section == "child":
                with open(source_file, "r", encoding="utf-8") as handle:
                    content = _retarget_spk_as_chi(handle.read())
                with open(target_file, "w", encoding="utf-8") as handle:
                    handle.write(content)
                age = extract_age(target_file, CORPUS_NAME)
                if age:
                    modify_cha_file(target_file, child_name, age)
            else:
                # Adults are kept without age so age-grouped analysis skips them.
                shutil.copy2(source_file, target_file)

            print(f"Copied and modified {source_file} to {target_file}")
