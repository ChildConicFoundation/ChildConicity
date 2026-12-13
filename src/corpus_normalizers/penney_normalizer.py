import os
import shutil

from src.corpus_normalizers.child_subdir_normalizer import extract_age, modify_cha_file

CORPUS_NAME = "Penney"


def process_directory(source_dir, target_dir):
    """Groups Penney Narrative and PictureNaming sessions by child stem.

    Reads only CHAT/; Phon mirrors the task tree and is not input.
    """
    os.makedirs(target_dir, exist_ok=True)
    chat_dir = os.path.join(source_dir, "CHAT")

    for task in sorted(os.listdir(chat_dir)):
        task_path = os.path.join(chat_dir, task)
        if not os.path.isdir(task_path):
            continue

        for file_name in sorted(os.listdir(task_path)):
            if not file_name.endswith(".cha"):
                continue

            child_name = os.path.splitext(file_name)[0]
            child_dir = os.path.join(target_dir, child_name)
            os.makedirs(child_dir, exist_ok=True)

            source_file = os.path.join(task_path, file_name)
            target_file = os.path.join(child_dir, f"{task}.cha")
            shutil.copy2(source_file, target_file)

            age = extract_age(source_file, CORPUS_NAME)
            if age:
                modify_cha_file(target_file, child_name, age)

            print(f"Copied and modified {source_file} to {target_file}")
