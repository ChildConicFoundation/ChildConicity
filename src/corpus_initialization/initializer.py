import os
import shutil
import tempfile
from dataclasses import dataclass
from functools import partial

from src.corpus_normalizers.normalizer import SUPPORTED_CORPORA, normalize

DEFAULT_SOURCE_ROOT = "Corpora"
DEFAULT_OUTPUT_ROOT = "Corpora_modified"


@dataclass
class CorpusInitializer:
    source_root: str = DEFAULT_SOURCE_ROOT
    output_root: str = DEFAULT_OUTPUT_ROOT

    def initialize_all(self):
        """Initializes all corpora."""
        print("Starting corpus initialization...")
        for corpus_name in SUPPORTED_CORPORA:
            self._initialize_corpus(corpus_name, partial(normalize, corpus_name))
        print("\nCorpus initialization completed!")

    def _source_dir(self, corpus_name):
        return os.path.join(self.source_root, corpus_name)

    def _output_dir(self, corpus_name):
        return os.path.join(self.output_root, corpus_name)

    def _initialize_corpus(self, corpus_name, processor):
        print(f"\nInitializing {corpus_name}...")
        output_dir = self._prepare_output_dir(corpus_name)
        try:
            processor(self._source_dir(corpus_name), output_dir)
        except Exception:
            self._discard_pending_output(corpus_name)
            raise
        self._commit_pending_output(corpus_name)
        print(f"{corpus_name} corpus initialized!")

    def _prepare_output_dir(self, corpus_name):
        os.makedirs(self.output_root, exist_ok=True)
        pending_dir = self._pending_output_dir(corpus_name)
        if os.path.exists(pending_dir):
            shutil.rmtree(pending_dir)
        os.makedirs(pending_dir, exist_ok=True)
        return pending_dir

    def _commit_pending_output(self, corpus_name):
        output_dir = self._output_dir(corpus_name)
        pending_dir = self._pending_output_dir(corpus_name)
        backup_dir = None
        if os.path.exists(output_dir):
            backup_dir = tempfile.mkdtemp(
                dir=self.output_root,
                prefix=f".{corpus_name}.previous.",
            )
            os.rmdir(backup_dir)
            os.replace(output_dir, backup_dir)
        try:
            os.replace(pending_dir, output_dir)
        except Exception:
            if backup_dir and os.path.exists(backup_dir):
                os.replace(backup_dir, output_dir)
            raise
        if backup_dir and os.path.exists(backup_dir):
            shutil.rmtree(backup_dir)

    def _discard_pending_output(self, corpus_name):
        pending_dir = self._pending_output_dir(corpus_name)
        if os.path.exists(pending_dir):
            shutil.rmtree(pending_dir)

    def _pending_output_dir(self, corpus_name):
        return os.path.join(self.output_root, f".{corpus_name}.pending")
