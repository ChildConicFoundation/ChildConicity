"""Normalizes the corpora that have moved off their one-off scripts.

The original eleven corpora are covered. Any other downloaded corpus is
rejected until it moves here.
"""

import os
import re
import shutil

from src.corpus_normalizers.child_subdir_normalizer import (
    extract_age as _age_from_id,
    modify_cha_file,
)

SUPPORTED_CORPORA = (
    "Bates",
    "Bloom",
    "Brent",
    "Brown",
    "HSLLD",
    "Kuczaj",
    "NewEngland",
    "Post",
    "Providence",
    "Sachs",
    "VanKleeck",
)

_HEADER_AGE_CORPORA = (
    "Bates",
    "Bloom",
    "Brown",
    "Kuczaj",
    "Post",
    "Providence",
    "Sachs",
)

_BATES_SESSION_SUFFIX = re.compile(r"(28$|st$|_.*$)")


def normalize(corpus_name, source_dir, target_dir):
    """Copies one corpus into the normalized layout and stamps each transcript."""
    if corpus_name == "Bates":
        _normalize_bates(source_dir, target_dir)
        return
    if corpus_name in ("Bloom", "Brown", "Post", "Providence"):
        _normalize_child_folders(source_dir, target_dir, corpus_name)
        return
    if corpus_name == "Brent":
        _normalize_brent(source_dir, target_dir)
        return
    if corpus_name == "HSLLD":
        _normalize_hslld(source_dir, target_dir)
        return
    if corpus_name in ("Kuczaj", "Sachs"):
        _normalize_flat_child(source_dir, target_dir, corpus_name)
        return
    if corpus_name == "NewEngland":
        _normalize_newengland(source_dir, target_dir)
        return
    if corpus_name == "VanKleeck":
        _normalize_vankleeck(source_dir, target_dir)
        return

    supported = _supported_names(SUPPORTED_CORPORA)
    raise ValueError(
        f"Unsupported corpus {corpus_name!r}. "
        f"Only {supported} can be normalized so far."
    )


def _supported_names(names):
    if len(names) < 2:
        return "".join(names)
    if len(names) == 2:
        return f"{names[0]} and {names[1]}"
    return ", ".join(names[:-1]) + f", and {names[-1]}"


def child_name(corpus_name, stem):
    """Returns the child id encoded in a Bates filename."""
    if corpus_name != "Bates":
        raise ValueError(f"{corpus_name!r} does not take the child name from the filename.")

    base = _BATES_SESSION_SUFFIX.sub("", stem).strip()
    return (base if base else stem).capitalize()


def read_age(corpus_name, file_path):
    """Reads the target child's age from a transcript header."""
    if corpus_name not in _HEADER_AGE_CORPORA:
        raise ValueError(f"Unsupported corpus {corpus_name!r}.")
    return _age_from_id(file_path, corpus_name)


def _normalize_bates(source_dir, target_dir):
    os.makedirs(target_dir, exist_ok=True)

    session_dirs = [
        entry
        for entry in os.listdir(source_dir)
        if os.path.isdir(os.path.join(source_dir, entry))
    ]

    for session in session_dirs:
        src_session = os.path.join(source_dir, session)
        tgt_session = os.path.join(target_dir, session)
        os.makedirs(tgt_session, exist_ok=True)

        for file_name in os.listdir(src_session):
            if not file_name.endswith(".cha"):
                continue

            source_file = os.path.join(src_session, file_name)
            target_file = os.path.join(tgt_session, file_name)
            shutil.copy2(source_file, target_file)

            name = child_name("Bates", os.path.splitext(file_name)[0])
            age = read_age("Bates", source_file)
            if age:
                modify_cha_file(target_file, name, age)

            print(f"Copied and modified {source_file} to {target_file}")


def _normalize_child_folders(source_dir, target_dir, corpus_name):
    if not os.path.exists(target_dir):
        os.makedirs(target_dir)

    subdirs = [
        entry
        for entry in os.listdir(source_dir)
        if os.path.isdir(os.path.join(source_dir, entry))
    ]

    for subdir in subdirs:
        subdir_path = os.path.join(source_dir, subdir)
        target_subdir = os.path.join(target_dir, subdir)
        if not os.path.exists(target_subdir):
            os.makedirs(target_subdir)

        for file_name in os.listdir(subdir_path):
            if not file_name.endswith(".cha"):
                continue

            source_file = os.path.join(subdir_path, file_name)
            target_file = os.path.join(target_subdir, file_name)
            shutil.copy2(source_file, target_file)

            age = read_age(corpus_name, source_file)
            if age:
                modify_cha_file(target_file, subdir, age)

            print(f"Copied and modified {source_file} to {target_file}")


_BRENT_MONTHS = {
    "jan": 1,
    "feb": 2,
    "mar": 3,
    "apr": 4,
    "may": 5,
    "jun": 6,
    "jul": 7,
    "aug": 8,
    "sep": 9,
    "oct": 10,
    "nov": 11,
    "dec": 12,
}


def _brent_age(content, file_path=None):
    """Reads a Brent age from the filename, then from the transcript."""
    try:
        years = 0
        months = 0
        days = 0

        if os.path.isfile(content):
            with open(content, "r", encoding="utf-8") as handle:
                content = handle.read()

        if file_path and "Brent" in file_path:
            file_name = os.path.basename(file_path)
            if file_name.endswith(".cha"):
                file_name = file_name[:-4]

                if file_name.startswith("m1-"):
                    match = re.match(r"m1-[rf](\d{2})([a-z]{3})(\d{2})", file_name)
                    if match:
                        day = int(match.group(1))
                        month = _BRENT_MONTHS.get(match.group(2).lower(), 0)
                        return f"0 years {month:02d} months {day:02d} days"
                elif len(file_name) >= 6:
                    years = int(file_name[0:2])
                    months = int(file_name[2:4])
                    days = int(file_name[4:6])
                    return f"{years} years {months:02d} months {days:02d} days"

        pid_match = re.search(r"@PID:.*?\|(\d+);(\d+)\|", content)
        if pid_match:
            years = int(pid_match.group(1))
            months = int(pid_match.group(2))
            return f"{years} years {months:02d} months {days:02d} days"

        id_match = re.search(r"@ID:.*?CHI\|(\d+);(\d+)\.", content)
        if id_match:
            years = int(id_match.group(1))
            months = int(id_match.group(2))
            return f"{years} years {months:02d} months {days:02d} days"

        utterance_match = re.search(r"\*CHI:\s*.*?(\d+)[;:]", content)
        if utterance_match:
            years = int(utterance_match.group(1))
            return f"{years} years {months:02d} months {days:02d} days"

        return "0 years 00 months 00 days"
    except Exception as exc:
        print(f"Error extracting age: {str(exc)}")
        return "0 years 00 months 00 days"


def _brent_child_name(content, file_path=None):
    """Reads a Brent child id from the folder, then from the transcript."""
    try:
        if file_path and "Brent" in file_path:
            match = re.search(r"Brent/([a-z]\d+)/", file_path)
            if match:
                return match.group(1)

        id_match = re.search(r"@ID:\s*eng\|([^|]+)\|CHI", content)
        if id_match:
            return id_match.group(1)

        participants_match = re.search(r"@Participants:\s*([^\n]+)", content)
        if participants_match:
            chi_match = re.search(r"CHI\s+([^,]+)", participants_match.group(1))
            if chi_match:
                return chi_match.group(1)

        pid_match = re.search(r"@PID:\s*([^\n]+)", content)
        if pid_match:
            child_match = re.search(r"Child:\s*([^,]+)", pid_match.group(1))
            if child_match:
                return child_match.group(1)

        comment_match = re.search(r"@Comment:\s*([^\n]+)", content)
        if comment_match:
            name_match = re.search(r"name:\s*([^,]+)", comment_match.group(1))
            if name_match:
                return name_match.group(1)

        return "Target_Child"
    except Exception as exc:
        print(f"Error extracting child name: {exc}")
        return "Target_Child"


def _brent_metadata(content, age, name):
    """Inserts or replaces Brent metadata after ``@Languages``."""
    if content is None:
        return ""

    lines = content.split("\n")
    new_lines = []
    languages_found = False
    age_added = False
    name_added = False

    for line in lines:
        if line.startswith("@ChildAge:") and age:
            new_lines.append(f"@ChildAge: {age}")
            age_added = True
        elif line.startswith("@ChildName:") and name:
            new_lines.append(f"@ChildName: {name}")
            name_added = True
        else:
            new_lines.append(line)

        if line.startswith("@Languages:") and not languages_found:
            languages_found = True
            if age and not age_added:
                new_lines.append(f"@ChildAge: {age}")
                age_added = True
            if name and not name_added:
                new_lines.append(f"@ChildName: {name}")
                name_added = True

    return "\n".join(new_lines)


def _write_brent_file(input_path, output_path):
    try:
        with open(input_path, "r", encoding="utf-8") as handle:
            content = handle.read()

        age = _brent_age(content, input_path)
        name = _brent_child_name(content, input_path)
        modified = _brent_metadata(content, age, name)

        with open(output_path, "w", encoding="utf-8") as handle:
            handle.write(modified)

        print(f"File modified successfully: {output_path}")
    except Exception as exc:
        print(f"Error processing file {input_path}: {str(exc)}")


def _normalize_brent(source_dir, target_dir):
    for root, _, files in os.walk(source_dir):
        for file_name in files:
            if not file_name.endswith(".cha"):
                continue

            file_path = os.path.join(root, file_name)
            if target_dir:
                relative = os.path.relpath(root, source_dir)
                output_root = os.path.join(target_dir, relative)
                os.makedirs(output_root, exist_ok=True)
                output_path = os.path.join(output_root, file_name)
            else:
                output_path = file_path

            _write_brent_file(file_path, output_path)


_HSLLD_TARGET_CHILD = re.compile(
    r"@ID:\s*eng\|HSLLD\|CHI\|(\d+);(\d+)\.(\d*)\|.*?\|Target_Child\|\|\|"
)
_HSLLD_CHILD_ID = re.compile(
    r"^(.+?)(?:fuzz|act|br|er|et|lw|md|mt|re|tp)\d+[a-z]*(?:pt\d+)?$"
)


def _hslld_has_target_child(file_path):
    with open(file_path, "r", encoding="utf-8") as handle:
        content = handle.read()
    return _HSLLD_TARGET_CHILD.search(content) is not None


def _hslld_age(file_path):
    with open(file_path, "r", encoding="utf-8") as handle:
        content = handle.read()

    match = _HSLLD_TARGET_CHILD.search(content)
    if match is None:
        return None

    years, months, days = match.groups()
    days = days if days else "0"
    return f"{years} years {months} months {days.zfill(2)} days"


def _hslld_child_name(file_path):
    stem = os.path.splitext(os.path.basename(file_path))[0]
    match = _HSLLD_CHILD_ID.match(stem)
    if match is None:
        return None
    return match.group(1)


def _normalize_hslld(source_dir, target_dir):
    os.makedirs(target_dir, exist_ok=True)

    for root, _, files in os.walk(source_dir):
        for file_name in sorted(files):
            if not file_name.endswith(".cha"):
                continue

            source_file = os.path.join(root, file_name)
            if not _hslld_has_target_child(source_file):
                print(f"Skipping file without target CHI: {source_file}")
                continue

            name = _hslld_child_name(source_file)
            age = _hslld_age(source_file)
            if name is None or age is None:
                print(f"Skipping non-normalizable file: {source_file}")
                continue

            target_subdir = os.path.join(target_dir, name)
            os.makedirs(target_subdir, exist_ok=True)
            target_file = os.path.join(target_subdir, file_name)
            shutil.copy2(source_file, target_file)
            modify_cha_file(target_file, name, age)

            print(f"Copied and modified {source_file} to {target_file}")


_FLAT_CHILD = {"Kuczaj": "Abe", "Sachs": "Naomi"}


def _normalize_flat_child(source_dir, target_dir, corpus_name):
    child = _FLAT_CHILD[corpus_name]
    os.makedirs(target_dir, exist_ok=True)

    target_subdir = os.path.join(target_dir, child)
    os.makedirs(target_subdir, exist_ok=True)

    for file_name in sorted(os.listdir(source_dir)):
        if not file_name.endswith(".cha"):
            continue

        source_file = os.path.join(source_dir, file_name)
        target_file = os.path.join(target_subdir, file_name)
        shutil.copy2(source_file, target_file)

        age = read_age(corpus_name, source_file)
        if age:
            modify_cha_file(target_file, child, age)

        print(f"Copied and modified {source_file} to {target_file}")


_NEW_ENGLAND_AGE = re.compile(r"@ID:\s*eng\|NewEngland\|CHI\|(\d+;\d+\.\d+)\|")


def _newengland_age(file_path):
    with open(file_path, "r", encoding="utf-8") as handle:
        content = handle.read()

    match = _NEW_ENGLAND_AGE.search(content)
    if match is None:
        return None

    years, rest = match.group(1).split(";")
    months, days = rest.split(".")
    return f"{years} years {months} months {days} days"


def _normalize_newengland(source_dir, target_dir):
    if not os.path.exists(target_dir):
        os.makedirs(target_dir)

    subdirs = [
        entry
        for entry in os.listdir(source_dir)
        if os.path.isdir(os.path.join(source_dir, entry))
    ]

    for index in range(1, 100):
        target_folder_path = os.path.join(target_dir, f"Target{index:02d}")
        if not os.path.exists(target_folder_path):
            os.makedirs(target_folder_path)

    for subdir in subdirs:
        subdir_path = os.path.join(source_dir, subdir)
        for file_name in os.listdir(subdir_path):
            if not file_name.endswith(".cha"):
                continue

            target_num = int(os.path.splitext(file_name)[0])
            target_folder = f"Target{target_num:02d}"
            source_file = os.path.join(subdir_path, file_name)
            target_file = os.path.join(target_dir, target_folder, f"{subdir}.cha")
            shutil.copy2(source_file, target_file)

            age = _newengland_age(source_file)
            if age:
                modify_cha_file(target_file, target_folder, age)

            print(f"Copied and modified {source_file} to {target_file}")


_VANKLEECK_AGE = re.compile(r"@ID:\s*eng\|VanKleeck\|CHI\|(\d+);(\d+)\.\|")
_VANKLEECK_CHILD = re.compile(r"([a-zA-Z]+)(?:\d+[a-z]*)?\.cha")


def _vankleeck_age(file_path):
    try:
        with open(file_path, "r", encoding="utf-8") as handle:
            content = handle.read()
    except FileNotFoundError:
        return None

    match = _VANKLEECK_AGE.search(content)
    if match is None:
        return None

    years, months = match.groups()
    return f"{years} years {months} months 0 days"


def _normalize_vankleeck(source_dir, target_dir):
    if not os.path.exists(target_dir):
        os.makedirs(target_dir)

    child_files = {}
    for file_name in os.listdir(source_dir):
        if not file_name.endswith(".cha"):
            continue

        match = _VANKLEECK_CHILD.match(file_name)
        if match is None:
            continue

        child_name = match.group(1).lower()
        child_files.setdefault(child_name, []).append(file_name)

    for child_name, files in child_files.items():
        child_dir = os.path.join(target_dir, child_name)
        if not os.path.exists(child_dir):
            os.makedirs(child_dir)

        for file_name in files:
            source_file = os.path.join(source_dir, file_name)
            target_file = os.path.join(child_dir, file_name)
            shutil.copy2(source_file, target_file)

            age = _vankleeck_age(source_file)
            if age:
                modify_cha_file(target_file, child_name, age)

            print(f"Copied and modified {source_file} to {target_file}")
