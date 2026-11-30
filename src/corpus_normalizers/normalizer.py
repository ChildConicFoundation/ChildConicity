"""Normalizes the corpora that have moved off their one-off scripts.

Corpora move here one at a time, in alphabetical order. Bates and Bloom
are covered. The others still use their own modules.
"""

import os
import re
import shutil

from src.corpus_normalizers.child_subdir_normalizer import (
    extract_age as _age_from_id,
    modify_cha_file,
)

SUPPORTED_CORPORA = ("Bates", "Bloom")

_BATES_SESSION_SUFFIX = re.compile(r"(28$|st$|_.*$)")


def normalize(corpus_name, source_dir, target_dir):
    """Copies one corpus into the normalized layout and stamps each transcript."""
    if corpus_name == "Bates":
        _normalize_bates(source_dir, target_dir)
        return
    if corpus_name == "Bloom":
        _normalize_child_folders(source_dir, target_dir, corpus_name)
        return

    supported = " and ".join(SUPPORTED_CORPORA)
    raise ValueError(
        f"Unsupported corpus {corpus_name!r}. "
        f"Only {supported} can be normalized so far."
    )


def child_name(corpus_name, stem):
    """Returns the child id encoded in a Bates filename."""
    if corpus_name != "Bates":
        raise ValueError(f"{corpus_name!r} does not take the child name from the filename.")

    base = _BATES_SESSION_SUFFIX.sub("", stem).strip()
    return (base if base else stem).capitalize()


def read_age(corpus_name, file_path):
    """Reads the target child's age from a transcript header."""
    if corpus_name not in SUPPORTED_CORPORA:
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
