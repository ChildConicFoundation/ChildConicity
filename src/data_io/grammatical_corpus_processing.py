from src.data_io.corpus_selection import (
    CORPUS_DATA_ROOT_KEY,
    TARGET_CORPORA,
    require_corpus_data_root,
)
from src.data_io.grammatical_formatter import GrammaticalDataFormatter
from src.data_io.reader import Reader, metadata_for_analysis
from src.quarterly_samples.grouping import get_age_quarter


def process_grammatical_data_with_formatter(
    corpus_data, grammatical_categories=None
):
    """
    Processes morphological data using GrammaticalDataFormatter,
    preserving the corpus hierarchy.
    """
    corpus_data = require_corpus_data_root(corpus_data)
    result = {CORPUS_DATA_ROOT_KEY: {}}
    formatter = GrammaticalDataFormatter(grammatical_categories=grammatical_categories)

    for corpus_name, corpus_data_current in _iter_target_corpora(corpus_data):
        processed_corpus = _process_corpus_directories(corpus_data_current, formatter)
        if processed_corpus:
            result[CORPUS_DATA_ROOT_KEY][corpus_name] = processed_corpus

    return result


def index_grammatical_transcripts(corpus_data):
    """List transcripts in analysis order and record the quarter of each age."""
    corpus_data = require_corpus_data_root(corpus_data)
    indexed_files = []
    quarters = set()
    reader = Reader()

    for _, corpus_data_current in _iter_target_corpora(corpus_data):
        for _, content in corpus_data_current.items():
            if not isinstance(content, dict) or "files" not in content:
                continue

            for file in content["files"]:
                file_path = file.get("metadata", {}).get("file_path", "")
                if not file_path.endswith(".cha"):
                    continue

                age = reader.read_child_age(file_path)
                if not age:
                    indexed_files.append((file, None))
                    continue

                quarter = get_age_quarter(age)
                indexed_files.append((file, quarter))
                quarters.add(quarter)

    return indexed_files, sorted(quarters)


def group_grammatical_quarter(
    indexed_files,
    quarter,
    grammatical_categories=None,
):
    """Read only the transcripts that belong to one age quarter."""
    from src.quarterly_samples.grouping import add_processed_file_to_age_groups

    grouped_data = {}
    processed_files = set()
    formatter = GrammaticalDataFormatter(grammatical_categories=grammatical_categories)

    for file, file_quarter in indexed_files:
        if file_quarter != quarter:
            continue

        processed_file = _process_file(file, formatter)
        if processed_file is None:
            continue

        add_processed_file_to_age_groups(
            grouped_data,
            processed_files,
            processed_file,
            release_source=True,
        )
        processed_file["children_data"] = None
        processed_file["other_children_data"] = None
        processed_file["adults_data"] = None
        processed_file["metadata"] = None
        formatter.reader.data = None

    return grouped_data


def group_grammatical_corpus_by_age(corpus_data, grammatical_categories=None):
    """Read each transcript, move its tokens into the matching quarter, then drop it."""
    indexed_files, quarters = index_grammatical_transcripts(corpus_data)
    grouped_data = {}
    for quarter in quarters:
        grouped_data.update(
            group_grammatical_quarter(
                indexed_files,
                quarter,
                grammatical_categories=grammatical_categories,
            )
        )
    return grouped_data


def run_grammatical_pipeline(
    corpus_data, output_dir, grammatical_categories=None, exporter_class=None
):
    from src.quarterly_samples import GrammaticalCategoriesExporter
    from src.quarterly_samples.grouping import release_grouped_quarter_rows

    if exporter_class is None:
        exporter_class = GrammaticalCategoriesExporter

    indexed_files, quarters = index_grammatical_transcripts(corpus_data)
    exporter = exporter_class(output_dir)
    exporter.begin_export()
    grouped_data = {}

    for quarter in quarters:
        quarter_group = group_grammatical_quarter(
            indexed_files,
            quarter,
            grammatical_categories=grammatical_categories,
        )
        quarter_data = quarter_group.get(quarter)
        if quarter_data is None:
            continue

        exporter.export_quarter(quarter, quarter_data, release_quarter=True)
        release_grouped_quarter_rows(quarter_data)
        grouped_data[quarter] = quarter_data

    outputs = exporter.finish_export()
    return {
        "grouped_data": grouped_data,
        "outputs": outputs,
    }


def collect_grammatical_categories(corpus_data):
    categories = set()
    corpus_data = require_corpus_data_root(corpus_data)

    for file in _iter_corpus_files(corpus_data.get(CORPUS_DATA_ROOT_KEY, {})):
        utterances = file.get("metadata", {}).get("morphological_utterances", [])
        for utterance in utterances:
            for token in utterance.get("tokens", []):
                category = token.get("category")
                if category:
                    categories.add(category)

    return sorted(categories)


def _iter_corpus_files(content):
    if isinstance(content, dict):
        files = content.get("files", [])
        for file in files:
            yield file

        for key, value in content.items():
            if key != "files":
                yield from _iter_corpus_files(value)


def _iter_target_corpora(corpus_data):
    corpus_root = corpus_data.get(CORPUS_DATA_ROOT_KEY, {})
    for corpus_name in TARGET_CORPORA:
        if corpus_name in corpus_root:
            yield corpus_name, corpus_root[corpus_name]


def _process_corpus_directories(corpus_data_current, formatter):
    processed_corpus = {}

    for dir_name, content in corpus_data_current.items():
        processed_directory = _process_directory_files(content, formatter)
        if processed_directory is not None:
            processed_corpus[dir_name] = processed_directory

    return processed_corpus


def _process_directory_files(content, formatter):
    if "files" not in content:
        return None

    processed_files = []
    for file in content["files"]:
        processed_file = _process_file(file, formatter)
        if processed_file is not None:
            processed_files.append(processed_file)

    return {"files": processed_files}


def _process_file(file, formatter):
    file_path = file["metadata"]["file_path"]
    if not file_path.endswith(".cha"):
        return None

    children_data, other_children_data, adults_data = formatter.format_cha_data_from(
        file_path
    )
    if children_data is None:
        return None

    metadata = metadata_for_analysis(file, formatter.reader)
    metadata["mlu_stats"] = formatter.last_mlu_stats

    return {
        "metadata": metadata,
        "children_data": children_data,
        "other_children_data": other_children_data,
        "adults_data": adults_data,
    }
