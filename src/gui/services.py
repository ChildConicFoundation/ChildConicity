import gc
import os

from src.analysis.age_group_analysis import (
    create_age_group_statistics,
    process_valid_words_by_age_group,
)
from src.analysis.grammatical_type_analysis import (
    DEFAULT_TYPE_COUNT_MODE,
    TYPE_COUNT_ONLY_ONCE,
    TYPE_COUNT_WITH_REPETITIONS,
    collect_grouped_grammatical_categories,
    create_grammatical_type_stats,
    create_grammatical_type_stats_by_category,
    empty_type_plot_group_stats,
    normalize_type_count_mode,
)
from src.analysis.iconicity_model import IconicityModel
from src.data_io.corpus_processing import process_data_with_formatter
from src.data_io.corpus_selection import (
    CORPUS_DATA_ROOT_KEY,
    discover_available_corpora,
    require_corpus_data_root_path,
)
from src.data_io.data_formatter import DataFormatter
from src.data_io.grammatical_corpus_processing import (
    group_grammatical_quarter,
    index_grammatical_transcripts,
    run_grammatical_pipeline,
)
from src.quarterly_samples import (
    GrammaticalCategoriesExporter,
    ValidWordsStatsExporter,
    group_data_by_age,
)
from src.quarterly_samples.grouping import release_grouped_quarter_rows
from src.quarterly_samples.rated_exporter import export_rated


DEFAULT_TOKENS_OUTPUT_DIR = "quarterly_valid_words"
DEFAULT_TYPES_OUTPUT_DIR = "quarterly_grammatical_categories"
DEFAULT_RATED_OUTPUT_DIR = "rated_quarterly_grammatical_categories"
DEFAULT_ICONICITY_CSV = "iconicity_ratings/iconicity_ratings_cleaned.csv"
DEFAULT_PLOTS_DIR = "iconic_vs_noniconic"
DEFAULT_DISTRIBUTION_DIR = "distribution"
DEFAULT_PLOT_COUNT_CRITERIA = ("adults", "children")
DEFAULT_GRAMMATICAL_CATEGORIES = (
    "noun",
    "verb",
    "adj",
    "adv",
    "pron",
    "det",
    "propn",
    "num",
    "adp",
    "aux",
    "part",
    "cconj",
    "sconj",
    "intj",
    "punct",
    "ls",
    "L2",
    "b",
    "c",
    "cm",
    "d",
    "f",
    "g",
    "i",
    "k",
    "l",
    "n",
    "o",
    "p",
    "q",
    "si",
    "t",
    "u",
    "wp",
    "x",
)


def load_corpus_data(processed_root, selected_corpora=None):
    """Indexes transcript paths without reading their contents.

    The analysis reads each file while it counts that file, then drops it.
    Keeping every parsed transcript in memory at once exhausted the machine.
    """
    require_corpus_data_root_path(processed_root)
    if selected_corpora is None:
        return _index_transcripts(processed_root)

    filtered_root = {}
    for corpus_name in selected_corpora:
        corpus_path = os.path.join(processed_root, corpus_name)
        try:
            indexed = _index_transcripts(corpus_path)
        except FileNotFoundError:
            continue

        if corpus_name in indexed:
            filtered_root[corpus_name] = indexed[corpus_name]

    return {CORPUS_DATA_ROOT_KEY: filtered_root}


def _index_transcripts(directory_path):
    base_dir = os.path.basename(os.path.normpath(directory_path))
    indexed = {}
    for item in os.listdir(directory_path):
        item_path = os.path.join(directory_path, item)
        if os.path.isdir(item_path):
            indexed[item] = _index_transcripts(item_path)[item]
        elif item.endswith(".cha"):
            indexed.setdefault("files", []).append(
                {"metadata": {"file_path": item_path}}
            )

    return {base_dir: indexed}


def _collect_garbage():
    gc.collect()


def get_available_corpora(processed_root):
    return discover_available_corpora(processed_root)


def get_available_categories(processed_root, selected_corpora=None):
    return list(DEFAULT_GRAMMATICAL_CATEGORIES)


def run_types_analysis(
    processed_root,
    selected_corpora=None,
    categories=None,
    output_dir=DEFAULT_TYPES_OUTPUT_DIR,
    iconicity_csv=DEFAULT_ICONICITY_CSV,
    generate_plots=False,
    plots_dir=None,
    plot_count_criteria=DEFAULT_PLOT_COUNT_CRITERIA,
    type_count_mode=DEFAULT_TYPE_COUNT_MODE,
):
    corpora_to_load = selected_corpora or get_available_corpora(processed_root)
    print(f"Loading processed corpus from {processed_root}...")
    print(
        "Corpora to load "
        f"({len(corpora_to_load)}): {', '.join(corpora_to_load) if corpora_to_load else '(none)'}"
    )
    corpus_data = load_corpus_data(processed_root, selected_corpora)
    print("Corpora loaded.")
    if not generate_plots:
        print("Processing grammatical data and exporting results...")
        result = run_grammatical_pipeline(
            corpus_data,
            output_dir=output_dir,
            grammatical_categories=categories,
        )
        print("Grammatical export completed.")
        result.pop("grouped_data", None)
        _collect_garbage()
        return result

    print("Exporting standard grammatical data for types...")
    print("Loading iconicity ratings...")
    formatter = DataFormatter()
    csv_data = formatter.format_csv_data_from(iconicity_csv)
    iconicity_model = IconicityModel(csv_data)
    selected_type_count_mode = normalize_type_count_mode(type_count_mode)

    indexed_files, quarters = index_grammatical_transcripts(corpus_data)
    exporter = GrammaticalCategoriesExporter(output_dir)
    exporter.begin_export()
    plot_accumulator = _new_type_plot_accumulator()

    for quarter in quarters:
        quarter_group = group_grammatical_quarter(
            indexed_files,
            quarter,
            grammatical_categories=categories,
        )
        quarter_data = quarter_group.get(quarter)
        if quarter_data is None:
            continue

        if categories is None:
            _accumulate_quarter_plot_stats(
                plot_accumulator,
                quarter,
                quarter_data,
                iconicity_model,
                selected_type_count_mode,
            )

        exporter.export_quarter(quarter, quarter_data, release_quarter=True)
        del quarter_group
        _collect_garbage()

    outputs = exporter.finish_export()
    print(
        "Standard grammatical export completed. "
        "The selected count mode only affects plots."
    )

    if categories is not None:
        print(
            "Reprocessing unfiltered data to preserve global plot totals..."
        )
        plot_accumulator = _new_type_plot_accumulator()
        for quarter in quarters:
            quarter_group = group_grammatical_quarter(indexed_files, quarter)
            quarter_data = quarter_group.get(quarter)
            if quarter_data is None:
                continue

            _accumulate_quarter_plot_stats(
                plot_accumulator,
                quarter,
                quarter_data,
                iconicity_model,
                selected_type_count_mode,
            )
            release_grouped_quarter_rows(quarter_data)
            del quarter_group
            _collect_garbage()

    plot_stats = _finalize_type_plot_stats(
        plot_accumulator,
        iconicity_model,
        categories_to_plot=categories,
    )

    print(
        "Generating type plots "
        f"con criterio de conteo: {_type_count_mode_label(selected_type_count_mode)}..."
    )
    result = {
        "outputs": outputs,
        "plot_outputs": _generate_type_plots(
            None,
            iconicity_model,
            categories_to_plot=categories,
            plot_count_criteria=plot_count_criteria,
            type_count_mode=selected_type_count_mode,
            plots_dir=plots_dir
            or _default_types_plots_dir(
                output_dir,
                categories,
                type_count_mode=selected_type_count_mode,
            ),
            plot_stats=plot_stats,
        ),
    }
    del plot_stats
    del corpus_data
    _collect_garbage()
    return result


# Currently considered deprecated. The GUI no longer offers this mode.
# The function stays so existing scripts can still run it.
def run_tokens_analysis(
    processed_root,
    selected_corpora=None,
    output_dir=DEFAULT_TOKENS_OUTPUT_DIR,
    iconicity_csv=DEFAULT_ICONICITY_CSV,
    generate_plots=False,
    plots_dir=DEFAULT_PLOTS_DIR,
    distribution_dir=DEFAULT_DISTRIBUTION_DIR,
):
    corpora_to_load = selected_corpora or get_available_corpora(processed_root)
    print(f"Loading processed corpus from {processed_root}...")
    print(
        "Corpora to load "
        f"({len(corpora_to_load)}): {', '.join(corpora_to_load) if corpora_to_load else '(none)'}"
    )
    corpus_data = load_corpus_data(processed_root, selected_corpora)
    print("Corpora loaded.")
    print("Processing corpus by tokens...")
    processed_data = process_data_with_formatter(corpus_data)
    del corpus_data
    _collect_garbage()
    grouped_data = group_data_by_age(processed_data, release_source=True)
    del processed_data
    _collect_garbage()

    print("Loading iconicity ratings...")
    formatter = DataFormatter()
    csv_data = formatter.format_csv_data_from(iconicity_csv)
    iconicity_model = IconicityModel(csv_data)

    print("Computing statistics by age group...")
    age_group_stats = create_age_group_statistics(grouped_data, iconicity_model)
    del grouped_data
    _collect_garbage()
    valid_words_stats = process_valid_words_by_age_group(
        age_group_stats, iconicity_model
    )
    del age_group_stats
    _collect_garbage()
    print("Exporting valid word statistics...")
    outputs = ValidWordsStatsExporter(output_dir).export(valid_words_stats)

    plot_outputs = None
    if generate_plots:
        print("Generating token plots...")
        plot_outputs = _generate_token_plots(
            valid_words_stats,
            plots_dir=plots_dir,
            distribution_dir=distribution_dir,
        )

    return {
        "valid_words_stats": valid_words_stats,
        "outputs": outputs,
        "plot_outputs": plot_outputs,
    }


def _generate_token_plots(valid_words_stats, plots_dir, distribution_dir):
    import os

    from src.visualization.data_analysis_plotter import DataAnalysisPlotter

    plotter = DataAnalysisPlotter(valid_words_stats)
    os.makedirs(plots_dir, exist_ok=True)
    os.makedirs(distribution_dir, exist_ok=True)

    by_age_path = os.path.join(plots_dir, "iconic_vs_non_iconic_by_age.png")
    adults_path = os.path.join(plots_dir, "iconic_vs_non_iconic_by_age_adults.png")
    children_path = os.path.join(plots_dir, "iconic_vs_non_iconic_by_age_children.png")
    all_adults_path = os.path.join(
        distribution_dir, "iconicity_distribution_all_adults.png"
    )
    all_children_path = os.path.join(
        distribution_dir, "iconicity_distribution_all_children.png"
    )

    plotter.plot_iconic_vs_non_iconic_by_age(by_age_path)
    plotter.plot_iconic_vs_non_iconic_by_age_adults(adults_path)
    plotter.plot_iconic_vs_non_iconic_by_age_children(children_path)
    plotter.plot_iconicity_distribution_by_age_group(save_dir=distribution_dir)
    plotter.plot_all_adults_iconicity_distribution(all_adults_path)
    plotter.plot_all_children_iconicity_distribution(all_children_path)

    return {
        "plots_dir": plots_dir,
        "distribution_dir": distribution_dir,
        "files": {
            "by_age": by_age_path,
            "adults": adults_path,
            "children": children_path,
            "all_adults_distribution": all_adults_path,
            "all_children_distribution": all_children_path,
        },
    }


def _new_type_plot_accumulator():
    return {
        "quarters": [],
        "total_stats": {},
        "category_stats": {},
        "categories": set(),
    }


def _accumulate_quarter_plot_stats(
    plot_accumulator,
    quarter,
    quarter_data,
    iconicity_model,
    type_count_mode,
):
    grouped_quarter = {quarter: quarter_data}
    plot_accumulator["quarters"].append(quarter)
    plot_accumulator["total_stats"].update(
        create_grammatical_type_stats(
            grouped_quarter,
            iconicity_model,
            count_mode=type_count_mode,
        )
    )
    plot_accumulator["categories"].update(
        collect_grouped_grammatical_categories(grouped_quarter)
    )
    quarter_category_stats = create_grammatical_type_stats_by_category(
        grouped_quarter,
        iconicity_model,
        count_mode=type_count_mode,
    )
    for category, stats_by_quarter in quarter_category_stats.items():
        plot_accumulator["category_stats"].setdefault(category, {}).update(
            stats_by_quarter
        )


def _finalize_type_plot_stats(
    plot_accumulator,
    iconicity_model,
    categories_to_plot=None,
):
    quarters = plot_accumulator["quarters"]
    total_stats = plot_accumulator["total_stats"]
    stats_by_scope = {"total": total_stats}
    category_stats = {}

    print(
        "Categories included in plots: "
        f"{len(plot_accumulator['categories'])}"
    )
    for category in sorted(plot_accumulator["categories"]):
        category_stats[category] = {}
        for quarter in quarters:
            category_stats[category][quarter] = plot_accumulator[
                "category_stats"
            ].get(category, {}).get(
                quarter,
                empty_type_plot_group_stats(iconicity_model),
            )

    selected_category_stats = _select_type_plot_categories(
        category_stats,
        categories_to_plot,
    )
    stats_by_scope.update(selected_category_stats)
    return stats_by_scope, total_stats


def _compute_type_plot_stats(
    grouped_data,
    iconicity_model,
    categories_to_plot=None,
    type_count_mode=DEFAULT_TYPE_COUNT_MODE,
):
    selected_type_count_mode = normalize_type_count_mode(type_count_mode)
    print("Preparing global statistics for plots...")
    total_stats = create_grammatical_type_stats(
        grouped_data,
        iconicity_model,
        count_mode=selected_type_count_mode,
    )
    stats_by_scope = {"total": total_stats}
    print("Preparing statistics by category...")
    category_stats = create_grammatical_type_stats_by_category(
        grouped_data,
        iconicity_model,
        count_mode=selected_type_count_mode,
    )
    selected_category_stats = _select_type_plot_categories(
        category_stats,
        categories_to_plot,
    )
    stats_by_scope.update(selected_category_stats)
    print(
        "Categories included in plots: "
        f"{len(selected_category_stats)}"
    )
    return stats_by_scope, total_stats


def _generate_type_plots(
    grouped_data,
    iconicity_model,
    plots_dir,
    categories_to_plot=None,
    plot_count_criteria=DEFAULT_PLOT_COUNT_CRITERIA,
    type_count_mode=DEFAULT_TYPE_COUNT_MODE,
    plot_stats=None,
):
    import os

    from src.visualization.data_analysis_plotter import DataAnalysisPlotter

    selected_type_count_mode = normalize_type_count_mode(type_count_mode)
    os.makedirs(plots_dir, exist_ok=True)

    if plot_stats is None:
        stats_by_scope, total_stats = _compute_type_plot_stats(
            grouped_data,
            iconicity_model,
            categories_to_plot=categories_to_plot,
            type_count_mode=selected_type_count_mode,
        )
    else:
        stats_by_scope, total_stats = plot_stats

    print(
        "Rendering images by age group: "
        f"{len(total_stats)}"
    )

    files = DataAnalysisPlotter(total_stats).plot_iconicity_distribution_scopes_by_age_group(
        stats_by_scope,
        save_dir=plots_dir,
        filename_prefix="iconicity_distribution_types",
        title_suffix=f" - Types ({_type_count_mode_label(selected_type_count_mode)})",
        speaker_groups_to_plot=plot_count_criteria,
        print_progress=True,
        print_warnings=False,
    )

    return {
        "plots_dir": plots_dir,
        "files": files,
    }


def _select_type_plot_categories(category_stats, categories_to_plot):
    if categories_to_plot is None:
        return category_stats

    selected_categories = {
        category.casefold()
        for category in categories_to_plot
    }
    return {
        category: stats
        for category, stats in category_stats.items()
        if category.casefold() in selected_categories
    }


def _default_types_plots_dir(
    output_dir,
    categories_to_plot=None,
    type_count_mode=DEFAULT_TYPE_COUNT_MODE,
):
    import os

    return os.path.join(
        output_dir or DEFAULT_TYPES_OUTPUT_DIR,
        _types_plots_dir_name(
            categories_to_plot,
            type_count_mode=type_count_mode,
        ),
    )


def _types_plots_dir_name(
    categories_to_plot=None,
    type_count_mode=DEFAULT_TYPE_COUNT_MODE,
):
    if categories_to_plot is None:
        base_name = "plots_count_criteria_all"
    else:
        categories = [
            _safe_plot_dir_part(category)
            for category in categories_to_plot
            if _safe_plot_dir_part(category)
        ]
        if not categories:
            base_name = "plots_count_criteria_all"
        else:
            base_name = "plots_count_criteria_" + "_".join(categories)

    if normalize_type_count_mode(type_count_mode) == TYPE_COUNT_ONLY_ONCE:
        return f"{base_name}_only_once"

    return base_name


def run_rated_export(
    source_dir=DEFAULT_TYPES_OUTPUT_DIR,
    output_dir=DEFAULT_RATED_OUTPUT_DIR,
    iconicity_csv=DEFAULT_ICONICITY_CSV,
):
    print(f"Enriching WordCount from {source_dir}...")
    export_rated(
        source_root=source_dir,
        output_root=output_dir,
        iconicity_csv=iconicity_csv,
    )
    print("Rated export completed.")
    return {
        "outputs": {
            "source_dir": source_dir,
            "output_dir": output_dir,
        }
    }


def _type_count_mode_label(type_count_mode):
    if type_count_mode == TYPE_COUNT_ONLY_ONCE:
        return "Only once"

    if type_count_mode == TYPE_COUNT_WITH_REPETITIONS:
        return "With repetitions"

    return "With repetitions"


def _safe_plot_dir_part(value):
    safe_chars = []
    for char in str(value).casefold():
        if char.isalnum():
            safe_chars.append(char)
        else:
            safe_chars.append("_")

    return "_".join("".join(safe_chars).split("_"))
