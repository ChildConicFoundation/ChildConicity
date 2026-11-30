"""Normalization engine.

Corpora move here one at a time, in alphabetical order. Bates and Bloom
are implemented; the other normalizers still own their own pipelines.
"""

import os
import re
import shutil

from src.corpus_normalizers.child_subdir_normalizer import (
    extract_age as extract_child_subdir_age,
    modify_cha_file,
)

SUPPORTED_CORPORA = ("Bates", "Bloom")

_BATES_SUFFIX = re.compile(r"(28$|st$|_.*$)")


def normalize_corpus(corpus_name, source_dir, target_dir):
    """Normalizes one corpus that has already moved into the engine."""
    if corpus_name == "Bates":
        _process_bates(source_dir, target_dir)
        return
    if corpus_name == "Bloom":
        _process_bloom(source_dir, target_dir)
        return

    raise ValueError(
        f"Unsupported corpus {corpus_name!r}. "
        "The engine currently normalizes only Bates and Bloom."
    )


def bates_child_name(stem):
    """Strips a Bates session suffix and capitalizes the child name."""
    base = _BATES_SUFFIX.sub("", stem).strip()
    return (base if base else stem).capitalize()


def bates_extract_age(file_path):
    return extract_child_subdir_age(file_path, "Bates")


def _process_bates(source_dir, target_dir):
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

            child_name = bates_child_name(os.path.splitext(file_name)[0])
            age = bates_extract_age(source_file)
            if age:
                modify_cha_file(target_file, child_name, age)

            print(f"Copied and modified {source_file} to {target_file}")


def bloom_extract_age(file_path):
    return extract_child_subdir_age(file_path, "Bloom")


def _process_bloom(source_dir, target_dir):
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

            age = bloom_extract_age(source_file)
            if age:
                modify_cha_file(target_file, subdir, age)

            print(f"Copied and modified {source_file} to {target_file}")
