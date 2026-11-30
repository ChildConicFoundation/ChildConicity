from pathlib import Path

from src.corpus_normalizers.child_subdir_normalizer import modify_cha_file
from src.corpus_normalizers.normalizer import _newengland_age as extract_age, normalize

CORPUS_NAME = "NewEngland"


def process_directory(source_dir, target_dir):
    normalize(CORPUS_NAME, source_dir, target_dir)


def main():
    """Main function that runs the reorganization process."""
    project_root = Path(__file__).parent.parent

    source_dir = project_root / "Corpora" / "NewEngland"
    corpus_modified_dir = project_root / "Corpora_modified"

    if not corpus_modified_dir.exists():
        corpus_modified_dir.mkdir()

    target_dir = corpus_modified_dir / "NewEngland"

    try:
        process_directory(str(source_dir), str(target_dir))
        print("Reorganization completed")
    except Exception as error:
        print(f"Error during reorganization: {str(error)}")
        raise


if __name__ == "__main__":
    main()
