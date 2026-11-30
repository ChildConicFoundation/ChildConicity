from src.data_io.data_formatter import DataFormatter

from src.corpus_normalizers.normalizer import (
    _brent_age,
    _brent_child_name,
    _brent_metadata,
    _normalize_brent,
    _write_brent_file,
)


class BrendManipulator:
    """Facade over Brent normalization. Callers still set base_dir and output_dir."""

    def __init__(self):
        self.base_dir = None
        self.output_dir = None
        self.formatter = DataFormatter()

    def process_directory(self):
        """Processes the Brend corpus directory."""
        if not self.base_dir:
            raise ValueError("base_dir is not configured")
        _normalize_brent(self.base_dir, self.output_dir)

    def process_file(self, input_path, output_path):
        """Processes an individual .cha file from the Brend corpus."""
        _write_brent_file(input_path, output_path)

    def extract_age(self, content, file_path=None):
        """Extracts the age from the file content."""
        return _brent_age(content, file_path)

    def extract_child_name(self, content, file_path=None):
        """Extracts the child name from the Brend file content."""
        return _brent_child_name(content, file_path)

    def add_metadata_to_content(self, content, age, child_name):
        """Adds metadata to the file content."""
        return _brent_metadata(content, age, child_name)
