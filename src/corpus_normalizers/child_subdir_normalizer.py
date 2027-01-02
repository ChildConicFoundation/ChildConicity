import os
import re
import shutil


def extract_age(file_path, corpus_name):
    """Extracts the age from the file .cha."""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

        # Accepts complete ages (1;06.26) or ages without an explicit day (2;01.)
        match = re.search(
            rf"@ID:\s*[^|\n]*\|{re.escape(corpus_name)}\|CHI\|(\d+);(\d+)\.(\d*)\|",
            content,
        )
        if match:
            years, months, days = match.groups()
            days = days if days else "0"
            return f"{years} years {months} months {days.zfill(2)} days"
    except FileNotFoundError:
        return None

    return None


def modify_cha_file(file_path, child_name, age):
    """Modifies the .cha file to add metadata normalizados."""
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    languages_pos = content.find("@Languages:")
    if languages_pos == -1:
        return

    end_of_line = content.find("\n", languages_pos)
    if end_of_line == -1:
        return

    new_content = (
        content[: end_of_line + 1]
        + f"@ChildName: {child_name}\n@ChildAge: {age}\n"
        + content[end_of_line + 1 :]
    )

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(new_content)


def process_directory(source_dir, target_dir, corpus_name):
    """Processes .cha files organized by child subfolders."""
    if not os.path.exists(target_dir):
        os.makedirs(target_dir)

    subdirs = [
        d for d in os.listdir(source_dir) if os.path.isdir(os.path.join(source_dir, d))
    ]

    for subdir in subdirs:
        subdir_path = os.path.join(source_dir, subdir)
        target_subdir = os.path.join(target_dir, subdir)
        if not os.path.exists(target_subdir):
            os.makedirs(target_subdir)

        for file in os.listdir(subdir_path):
            if not file.endswith(".cha"):
                continue

            source_file = os.path.join(subdir_path, file)
            target_file = os.path.join(target_subdir, file)
            shutil.copy2(source_file, target_file)

            age = extract_age(source_file, corpus_name)
            if age:
                modify_cha_file(target_file, subdir, age)

            print(f"Copied and modified {source_file} to {target_file}")


def process_single_child_directory(
    source_dir,
    target_dir,
    corpus_name,
    child_name,
    prefixed_subdirs=(),
):
    """Processes flat .cha files that all belong to one child.

    ``prefixed_subdirs`` are optional folders next to the root transcripts
    (for example Braunwald ``0diary``). Their files are kept with
    ``{subdir}_{filename}`` so they do not overwrite a root session of the
    same name.
    """
    os.makedirs(target_dir, exist_ok=True)

    target_subdir = os.path.join(target_dir, child_name)
    os.makedirs(target_subdir, exist_ok=True)

    _copy_cha_files(
        source_dir,
        target_subdir,
        corpus_name,
        child_name,
        name_prefix="",
    )

    for subdir in prefixed_subdirs:
        subdir_path = os.path.join(source_dir, subdir)
        if not os.path.isdir(subdir_path):
            continue
        _copy_cha_files(
            subdir_path,
            target_subdir,
            corpus_name,
            child_name,
            name_prefix=f"{subdir}_",
        )


def _copy_cha_files(source_dir, target_subdir, corpus_name, child_name, name_prefix):
    for file_name in sorted(os.listdir(source_dir)):
        if not file_name.endswith(".cha"):
            continue

        source_file = os.path.join(source_dir, file_name)
        target_file = os.path.join(target_subdir, f"{name_prefix}{file_name}")
        shutil.copy2(source_file, target_file)

        age = extract_age(source_file, corpus_name)
        if age:
            modify_cha_file(target_file, child_name, age)

        print(f"Copied and modified {source_file} to {target_file}")
