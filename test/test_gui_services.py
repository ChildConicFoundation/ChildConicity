from unittest.mock import patch

import pytest

from src.analysis.grammatical_type_analysis import (
    create_grammatical_type_stats,
    create_grammatical_type_stats_by_category,
    empty_type_plot_group_stats,
)
from src.gui.services import (
    DEFAULT_GRAMMATICAL_CATEGORIES,
    TYPE_COUNT_ONLY_ONCE,
    TYPE_COUNT_WITH_REPETITIONS,
    _accumulate_quarter_plot_stats,
    _finalize_type_plot_stats,
    _generate_token_plots,
    _generate_type_plots,
    _new_type_plot_accumulator,
    _safe_plot_dir_part,
    _select_type_plot_categories,
    _type_count_mode_label,
    _types_plots_dir_name,
    get_available_categories,
    get_available_corpora,
    load_corpus_data,
    run_rated_export,
    run_tokens_analysis,
    run_types_analysis,
)


def test_load_corpus_data_rejects_custom_processed_root():
    with pytest.raises(ValueError, match="Corpora_modified"):
        load_corpus_data("/data/CustomRoot")


def test_load_corpus_data_rejects_custom_processed_root_with_selected_corpora():
    with pytest.raises(ValueError, match="Corpora_modified"):
        load_corpus_data("/data/CustomRoot", selected_corpora=["Post"])


def test_get_available_corpora_delegates_to_discovery():
    with patch("src.gui.services.discover_available_corpora") as mock_discover:
        mock_discover.return_value = ["Brent", "Post"]

        result = get_available_corpora("Corpora_modified")

    assert result == ["Brent", "Post"]


def test_load_corpus_data_indexes_paths_without_reading_transcripts(tmp_path):
    root = tmp_path / "Corpora_modified"
    transcript = root / "Post" / "Lew" / "a.cha"
    transcript.parent.mkdir(parents=True)
    marker = "UNIQUE_TRANSCRIPT_MARKER"
    transcript.write_text(f"*CHI:\t{marker} .\n", encoding="utf-8")
    (root / "notes.txt").write_text(marker, encoding="utf-8")

    result = load_corpus_data(str(root))

    assert result == {
        "Corpora_modified": {
            "Post": {
                "Lew": {
                    "files": [{"metadata": {"file_path": str(transcript)}}],
                }
            }
        }
    }
    assert marker not in str(result)


def test_load_corpus_data_reads_and_filters_selected_corpora(tmp_path):
    root = tmp_path / "Corpora_modified"
    selected = root / "Post" / "Lew" / "a.cha"
    ignored = root / "Bloom" / "Peter" / "b.cha"
    selected.parent.mkdir(parents=True)
    ignored.parent.mkdir(parents=True)
    selected.write_text("*CHI:\tball .\n", encoding="utf-8")
    ignored.write_text("*CHI:\tignore .\n", encoding="utf-8")

    result = load_corpus_data(str(root), selected_corpora=["Post"])

    assert result == {
        "Corpora_modified": {
            "Post": {
                "Lew": {
                    "files": [{"metadata": {"file_path": str(selected)}}],
                }
            }
        }
    }


def test_load_corpus_data_skips_missing_selected_corpora(tmp_path):
    root = tmp_path / "Corpora_modified"
    root.mkdir()

    result = load_corpus_data(str(root), selected_corpora=["Missing"])

    assert result == {"Corpora_modified": {}}


def test_get_available_categories_returns_static_categories():
    result = get_available_categories(
        "Corpora_modified", selected_corpora=["Post"]
    )

    assert result == list(DEFAULT_GRAMMATICAL_CATEGORIES)


def test_run_types_analysis_delegates_to_grammatical_pipeline():
    with patch("src.gui.services.load_corpus_data") as mock_load_corpus_data:
        with patch("src.gui.services.run_grammatical_pipeline") as mock_run_pipeline:
            mock_load_corpus_data.return_value = {"Corpora_modified": {"Post": {}}}
            mock_run_pipeline.return_value = {"outputs": {"children": {}}}

            result = run_types_analysis(
                "Corpora_modified",
                selected_corpora=["Post"],
                categories=["noun"],
                output_dir="output_types",
            )

    assert result == {"outputs": {"children": {}}}
    mock_run_pipeline.assert_called_once_with(
        {"Corpora_modified": {"Post": {}}},
        output_dir="output_types",
        grammatical_categories=["noun"],
    )


def test_run_types_analysis_can_generate_type_plots():
    with patch("src.gui.services.load_corpus_data") as mock_load_corpus_data:
        with patch(
            "src.gui.services.index_grammatical_transcripts"
        ) as mock_index:
            with patch(
                "src.gui.services.group_grammatical_quarter"
            ) as mock_group:
                with patch(
                    "src.gui.services.GrammaticalCategoriesExporter.begin_export"
                ):
                    with patch(
                        "src.gui.services.GrammaticalCategoriesExporter.export_quarter"
                    ) as mock_export_quarter:
                        with patch(
                            "src.gui.services.GrammaticalCategoriesExporter.finish_export"
                        ) as mock_finish:
                            with patch(
                                "src.gui.services.DataFormatter.format_csv_data_from"
                            ) as mock_csv:
                                with patch(
                                    "src.gui.services.IconicityModel"
                                ) as mock_model:
                                    with patch(
                                        "src.gui.services._accumulate_quarter_plot_stats"
                                    ) as mock_accumulate:
                                        with patch(
                                            "src.gui.services._finalize_type_plot_stats"
                                        ) as mock_stats:
                                            with patch(
                                                "src.gui.services._generate_type_plots"
                                            ) as mock_plots:
                                                mock_load_corpus_data.return_value = {
                                                    "Corpora_modified": {"Post": {}}
                                                }
                                                mock_index.return_value = (
                                                    [("file", "01Y01Q")],
                                                    ["01Y01Q"],
                                                )
                                                mock_group.return_value = {
                                                    "01Y01Q": {"children_data": {}}
                                                }
                                                mock_finish.return_value = {
                                                    "children": {}
                                                }
                                                mock_csv.return_value = {
                                                    "1": {"word": "ball"}
                                                }
                                                mock_model.return_value = object()
                                                mock_stats.return_value = (
                                                    {"total": {}},
                                                    {"01Y01Q": {}},
                                                )
                                                mock_plots.return_value = {
                                                    "plots_dir": "plots_types"
                                                }

                                                result = run_types_analysis(
                                                    "Corpora_modified",
                                                    output_dir="output_types",
                                                    iconicity_csv="iconicity.csv",
                                                    generate_plots=True,
                                                    plots_dir="plots_types",
                                                )

    assert result["plot_outputs"] == {"plots_dir": "plots_types"}
    mock_csv.assert_called_once_with("iconicity.csv")
    mock_group.assert_called_once_with(
        [("file", "01Y01Q")],
        "01Y01Q",
        grammatical_categories=None,
    )
    mock_export_quarter.assert_called_once_with(
        "01Y01Q",
        {"children_data": {}},
        release_quarter=True,
    )
    mock_accumulate.assert_called_once()
    mock_plots.assert_called_once_with(
        None,
        mock_model.return_value,
        categories_to_plot=None,
        plot_count_criteria=("adults", "children"),
        type_count_mode="with_repetitions",
        plots_dir="plots_types",
        plot_stats=({"total": {}}, {"01Y01Q": {}}),
    )


def test_run_types_analysis_uses_category_named_plots_dir_by_default():
    with patch("src.gui.services.load_corpus_data") as mock_load_corpus_data:
        with patch(
            "src.gui.services.index_grammatical_transcripts"
        ) as mock_index:
            with patch(
                "src.gui.services.group_grammatical_quarter"
            ) as mock_group:
                with patch(
                    "src.gui.services.GrammaticalCategoriesExporter.begin_export"
                ):
                    with patch(
                        "src.gui.services.GrammaticalCategoriesExporter.export_quarter"
                    ) as mock_export_quarter:
                        with patch(
                            "src.gui.services.GrammaticalCategoriesExporter.finish_export"
                        ) as mock_finish:
                            with patch(
                                "src.gui.services.DataFormatter.format_csv_data_from"
                            ):
                                with patch(
                                    "src.gui.services.IconicityModel"
                                ) as mock_model:
                                    with patch(
                                        "src.gui.services._accumulate_quarter_plot_stats"
                                    ) as mock_accumulate:
                                        with patch(
                                            "src.gui.services._finalize_type_plot_stats"
                                        ) as mock_stats:
                                            with patch(
                                                "src.gui.services._generate_type_plots"
                                            ) as mock_plots:
                                                corpus_data = {
                                                    "Corpora_modified": {"Post": {}}
                                                }
                                                mock_load_corpus_data.return_value = (
                                                    corpus_data
                                                )
                                                mock_index.return_value = (
                                                    [("file", "01Y01Q")],
                                                    ["01Y01Q"],
                                                )
                                                mock_group.side_effect = [
                                                    {
                                                        "01Y01Q": {
                                                            "children_data": {}
                                                        }
                                                    },
                                                    {
                                                        "01Y01Q": {
                                                            "children_data": {}
                                                        }
                                                    },
                                                ]
                                                mock_finish.return_value = {
                                                    "children": {}
                                                }
                                                mock_model.return_value = object()
                                                mock_stats.return_value = (
                                                    {"total": {}},
                                                    {"01Y01Q": {}},
                                                )
                                                mock_plots.return_value = {
                                                    "plots_dir": "ignored"
                                                }

                                                run_types_analysis(
                                                    "Corpora_modified",
                                                    categories=["adj", "noun"],
                                                    output_dir="output_types",
                                                    generate_plots=True,
                                                )

    mock_index.assert_called_once_with(corpus_data)
    assert mock_group.call_args_list[0].args == (
        [("file", "01Y01Q")],
        "01Y01Q",
    )
    assert mock_group.call_args_list[0].kwargs == {
        "grammatical_categories": ["adj", "noun"]
    }
    assert mock_group.call_args_list[1].args == (
        [("file", "01Y01Q")],
        "01Y01Q",
    )
    mock_export_quarter.assert_called_once_with(
        "01Y01Q",
        {"children_data": {}},
        release_quarter=True,
    )
    mock_accumulate.assert_called_once()
    mock_stats.assert_called_once()
    mock_plots.assert_called_once_with(
        None,
        mock_model.return_value,
        categories_to_plot=["adj", "noun"],
        plot_count_criteria=("adults", "children"),
        type_count_mode="with_repetitions",
        plots_dir="output_types/plots_count_criteria_adj_noun",
        plot_stats=({"total": {}}, {"01Y01Q": {}}),
    )


def test_run_types_analysis_uses_only_once_plots_dir_suffix_by_default():
    with patch("src.gui.services.load_corpus_data") as mock_load_corpus_data:
        with patch(
            "src.gui.services.index_grammatical_transcripts"
        ) as mock_index:
            with patch(
                "src.gui.services.group_grammatical_quarter"
            ) as mock_group:
                with patch(
                    "src.gui.services.GrammaticalCategoriesExporter.begin_export"
                ):
                    with patch(
                        "src.gui.services.GrammaticalCategoriesExporter.export_quarter"
                    ):
                        with patch(
                            "src.gui.services.GrammaticalCategoriesExporter.finish_export"
                        ) as mock_finish:
                            with patch(
                                "src.gui.services.DataFormatter.format_csv_data_from"
                            ):
                                with patch(
                                    "src.gui.services.IconicityModel"
                                ) as mock_model:
                                    with patch(
                                        "src.gui.services._accumulate_quarter_plot_stats"
                                    ):
                                        with patch(
                                            "src.gui.services._finalize_type_plot_stats"
                                        ) as mock_stats:
                                            with patch(
                                                "src.gui.services._generate_type_plots"
                                            ) as mock_plots:
                                                mock_load_corpus_data.return_value = {
                                                    "Corpora_modified": {"Post": {}}
                                                }
                                                mock_index.return_value = (
                                                    [("file", "01Y01Q")],
                                                    ["01Y01Q"],
                                                )
                                                mock_group.return_value = {
                                                    "01Y01Q": {"children_data": {}}
                                                }
                                                mock_finish.return_value = {
                                                    "children": {}
                                                }
                                                mock_model.return_value = object()
                                                mock_stats.return_value = (
                                                    {"total": {}},
                                                    {"01Y01Q": {}},
                                                )
                                                mock_plots.return_value = {
                                                    "plots_dir": "ignored"
                                                }

                                                run_types_analysis(
                                                    "Corpora_modified",
                                                    output_dir="output_types",
                                                    generate_plots=True,
                                                    type_count_mode=TYPE_COUNT_ONLY_ONCE,
                                                )

    mock_plots.assert_called_once_with(
        None,
        mock_model.return_value,
        categories_to_plot=None,
        plot_count_criteria=("adults", "children"),
        type_count_mode=TYPE_COUNT_ONLY_ONCE,
        plots_dir="output_types/plots_count_criteria_all_only_once",
        plot_stats=({"total": {}}, {"01Y01Q": {}}),
    )


def test_run_tokens_analysis_exports_valid_word_stats():
    with patch("src.gui.services.load_corpus_data") as mock_load_corpus_data:
        with patch("src.gui.services.process_data_with_formatter") as mock_process:
            with patch("src.gui.services.group_data_by_age") as mock_group:
                with patch("src.gui.services.DataFormatter.format_csv_data_from") as mock_csv:
                    with patch("src.gui.services.IconicityModel") as mock_model:
                        with patch(
                            "src.gui.services.create_age_group_statistics"
                        ) as mock_age_stats:
                            with patch(
                                "src.gui.services.process_valid_words_by_age_group"
                            ) as mock_valid_words:
                                with patch(
                                    "src.gui.services.ValidWordsStatsExporter.export"
                                ) as mock_export:
                                    mock_load_corpus_data.return_value = {
                                        "Corpora_modified": {"Post": {}}
                                    }
                                    mock_process.return_value = {"processed": True}
                                    mock_group.return_value = {"01Y01Q": {}}
                                    mock_csv.return_value = {"1": {"word": "wow"}}
                                    mock_model.return_value = object()
                                    mock_age_stats.return_value = {"01Y01Q": {}}
                                    mock_valid_words.return_value = {
                                        "01Y01Q": {"children": {}, "adults": {}}
                                    }
                                    mock_export.return_value = {"children": {}}

                                    result = run_tokens_analysis(
                                        "Corpora_modified",
                                        selected_corpora=["Post"],
                                        output_dir="output_tokens",
                                        iconicity_csv="iconicity.csv",
                                        generate_plots=False,
                                    )

    assert result["outputs"] == {"children": {}}
    assert result["plot_outputs"] is None
    mock_export.assert_called_once_with(
        {"01Y01Q": {"children": {}, "adults": {}}}
    )


def test_run_tokens_analysis_can_generate_token_plots():
    with patch("src.gui.services.load_corpus_data") as mock_load_corpus_data:
        with patch("src.gui.services.process_data_with_formatter"):
            with patch("src.gui.services.group_data_by_age"):
                with patch("src.gui.services.DataFormatter.format_csv_data_from"):
                    with patch("src.gui.services.IconicityModel"):
                        with patch("src.gui.services.create_age_group_statistics"):
                            with patch("src.gui.services.process_valid_words_by_age_group") as mock_valid_words:
                                with patch("src.gui.services.ValidWordsStatsExporter.export"):
                                    with patch("src.gui.services._generate_token_plots") as mock_plots:
                                        mock_load_corpus_data.return_value = {
                                            "Corpora_modified": {"Post": {}}
                                        }
                                        mock_valid_words.return_value = {"01Y01Q": {}}
                                        mock_plots.return_value = {"plots_dir": "token-plots"}

                                        result = run_tokens_analysis(
                                            "Corpora_modified",
                                            selected_corpora=["Post"],
                                            generate_plots=True,
                                            plots_dir="token-plots",
                                            distribution_dir="token-dist",
                                        )

    assert result["plot_outputs"] == {"plots_dir": "token-plots"}
    mock_plots.assert_called_once_with(
        {"01Y01Q": {}},
        plots_dir="token-plots",
        distribution_dir="token-dist",
    )


def test_generate_token_plots_asks_the_plotter_for_each_figure(tmp_path):
    with patch(
        "src.visualization.data_analysis_plotter.DataAnalysisPlotter"
    ) as plotter_cls:
        result = _generate_token_plots(
            {"01Y01Q": {}},
            plots_dir=str(tmp_path / "plots"),
            distribution_dir=str(tmp_path / "distribution"),
        )

    plotter = plotter_cls.return_value
    plotter.plot_iconic_vs_non_iconic_by_age.assert_called_once()
    plotter.plot_iconic_vs_non_iconic_by_age_adults.assert_called_once()
    plotter.plot_iconic_vs_non_iconic_by_age_children.assert_called_once()
    plotter.plot_iconicity_distribution_by_age_group.assert_called_once()
    plotter.plot_all_adults_iconicity_distribution.assert_called_once()
    plotter.plot_all_children_iconicity_distribution.assert_called_once()
    assert result["plots_dir"].endswith("plots")
    assert set(result["files"]) == {
        "by_age",
        "adults",
        "children",
        "all_adults_distribution",
        "all_children_distribution",
    }


def test_generate_type_plots_keeps_only_the_requested_categories(tmp_path):
    with patch(
        "src.gui.services.create_grammatical_type_stats",
        return_value={"01Y01Q": {}},
    ):
        with patch(
            "src.gui.services.create_grammatical_type_stats_by_category",
            return_value={"noun": {"01Y01Q": {}}, "verb": {"01Y01Q": {}}},
        ):
            with patch(
                "src.visualization.data_analysis_plotter.DataAnalysisPlotter"
            ) as plotter_cls:
                plotter_cls.return_value.plot_iconicity_distribution_scopes_by_age_group.return_value = [
                    "noun.png"
                ]

                result = _generate_type_plots(
                    {"01Y01Q": {}},
                    object(),
                    plots_dir=str(tmp_path / "plots"),
                    categories_to_plot=["Noun"],
                )

    stats_by_scope = plotter_cls.return_value.plot_iconicity_distribution_scopes_by_age_group.call_args.args[0]
    assert set(stats_by_scope) == {"total", "noun"}
    assert result["files"] == ["noun.png"]


def test_plot_directory_names_drop_empty_and_unknown_count_modes():
    assert _select_type_plot_categories({"noun": 1}, None) == {"noun": 1}
    assert _select_type_plot_categories({"noun": 1, "verb": 2}, ["VERB"]) == {"verb": 2}
    assert _types_plots_dir_name([""]) == "plots_count_criteria_all"
    assert _types_plots_dir_name(["noun-verb"]) == "plots_count_criteria_noun_verb"
    assert _safe_plot_dir_part("noun-verb") == "noun_verb"
    assert _type_count_mode_label(TYPE_COUNT_ONLY_ONCE) == "Only once"
    assert _type_count_mode_label(TYPE_COUNT_WITH_REPETITIONS) == "With repetitions"
    assert _type_count_mode_label("other") == "With repetitions"


def test_quarter_plot_stats_match_the_full_grouped_corpus():
    grouped_data = {
        "01Y01Q": {
            "children_data": {
                "1": {"category": "noun", "lemma": "ball", "count": 2},
            },
            "adults_data": {
                "1": {"category": "verb", "lemma": "look", "count": 1},
            },
        },
        "01Y02Q": {
            "children_data": {
                "1": {"category": "adj", "lemma": "big", "count": 1},
            },
            "adults_data": {},
        },
    }

    class FakeIconicityModel:
        def get_all_word_data(self):
            return {"ball": {"rating": 3.3}, "look": {"rating": 5.6}}

    model = FakeIconicityModel()
    accumulator = _new_type_plot_accumulator()
    for quarter, quarter_data in grouped_data.items():
        _accumulate_quarter_plot_stats(
            accumulator,
            quarter,
            quarter_data,
            model,
            TYPE_COUNT_WITH_REPETITIONS,
        )

    streamed_stats, streamed_total = _finalize_type_plot_stats(
        accumulator,
        model,
        categories_to_plot=["noun", "adj"],
    )
    full_total = create_grammatical_type_stats(grouped_data, model)
    full_by_category = create_grammatical_type_stats_by_category(
        grouped_data,
        model,
    )

    assert streamed_total == full_total
    assert streamed_stats["total"] == full_total
    assert streamed_stats["noun"] == {
        "01Y01Q": full_by_category["noun"]["01Y01Q"],
        "01Y02Q": empty_type_plot_group_stats(model),
    }
    assert streamed_stats["adj"]["01Y01Q"]["children"]["total_words"] == 0
    assert "verb" not in streamed_stats


def test_run_types_analysis_skips_quarters_without_grouped_rows():
    with patch("src.gui.services.load_corpus_data") as mock_load_corpus_data:
        with patch(
            "src.gui.services.index_grammatical_transcripts"
        ) as mock_index:
            with patch(
                "src.gui.services.group_grammatical_quarter"
            ) as mock_group:
                with patch(
                    "src.gui.services.GrammaticalCategoriesExporter.begin_export"
                ):
                    with patch(
                        "src.gui.services.GrammaticalCategoriesExporter.export_quarter"
                    ) as mock_export_quarter:
                        with patch(
                            "src.gui.services.GrammaticalCategoriesExporter.finish_export"
                        ) as mock_finish:
                            with patch(
                                "src.gui.services.DataFormatter.format_csv_data_from"
                            ):
                                with patch("src.gui.services.IconicityModel"):
                                    with patch(
                                        "src.gui.services._accumulate_quarter_plot_stats"
                                    ) as mock_accumulate:
                                        with patch(
                                            "src.gui.services._finalize_type_plot_stats",
                                            return_value=({"total": {}}, {}),
                                        ):
                                            with patch(
                                                "src.gui.services._generate_type_plots",
                                                return_value={"plots_dir": "plots"},
                                            ):
                                                mock_load_corpus_data.return_value = {
                                                    "Corpora_modified": {"Post": {}}
                                                }
                                                mock_index.return_value = (
                                                    [("file", "01Y01Q")],
                                                    ["01Y01Q", "01Y02Q"],
                                                )
                                                mock_group.side_effect = [
                                                    {},
                                                    {"01Y02Q": {"children_data": {}}},
                                                ]
                                                mock_finish.return_value = {
                                                    "children": {}
                                                }

                                                run_types_analysis(
                                                    "Corpora_modified",
                                                    output_dir="output_types",
                                                    generate_plots=True,
                                                    plots_dir="plots",
                                                )

    mock_export_quarter.assert_called_once_with(
        "01Y02Q",
        {"children_data": {}},
        release_quarter=True,
    )
    mock_accumulate.assert_called_once()


def test_run_types_analysis_reprocesses_unfiltered_quarters_for_category_plots():
    with patch("src.gui.services.load_corpus_data") as mock_load_corpus_data:
        with patch(
            "src.gui.services.index_grammatical_transcripts"
        ) as mock_index:
            with patch(
                "src.gui.services.group_grammatical_quarter"
            ) as mock_group:
                with patch(
                    "src.gui.services.GrammaticalCategoriesExporter.begin_export"
                ):
                    with patch(
                        "src.gui.services.GrammaticalCategoriesExporter.export_quarter"
                    ):
                        with patch(
                            "src.gui.services.GrammaticalCategoriesExporter.finish_export",
                            return_value={"children": {}},
                        ):
                            with patch(
                                "src.gui.services.DataFormatter.format_csv_data_from"
                            ):
                                with patch("src.gui.services.IconicityModel"):
                                    with patch(
                                        "src.gui.services._accumulate_quarter_plot_stats"
                                    ) as mock_accumulate:
                                        with patch(
                                            "src.gui.services._finalize_type_plot_stats",
                                            return_value=({"total": {}}, {}),
                                        ):
                                            with patch(
                                                "src.gui.services._generate_type_plots",
                                                return_value={"plots_dir": "plots"},
                                            ):
                                                mock_load_corpus_data.return_value = {
                                                    "Corpora_modified": {"Post": {}}
                                                }
                                                mock_index.return_value = (
                                                    [("file", "01Y01Q")],
                                                    ["01Y01Q", "01Y02Q"],
                                                )
                                                mock_group.side_effect = [
                                                    {
                                                        "01Y01Q": {
                                                            "children_data": {}
                                                        }
                                                    },
                                                    {
                                                        "01Y02Q": {
                                                            "children_data": {}
                                                        }
                                                    },
                                                    {},
                                                    {
                                                        "01Y02Q": {
                                                            "children_data": {}
                                                        }
                                                    },
                                                ]

                                                run_types_analysis(
                                                    "Corpora_modified",
                                                    categories=["noun"],
                                                    output_dir="output_types",
                                                    generate_plots=True,
                                                    plots_dir="plots",
                                                )

    mock_accumulate.assert_called_once()


def test_generate_type_plots_uses_precomputed_plot_stats(tmp_path):
    with patch(
        "src.visualization.data_analysis_plotter.DataAnalysisPlotter"
    ) as plotter_cls:
        plotter_cls.return_value.plot_iconicity_distribution_scopes_by_age_group.return_value = [
            "total.png"
        ]

        result = _generate_type_plots(
            None,
            object(),
            plots_dir=str(tmp_path / "plots"),
            plot_stats=({"total": {"01Y01Q": {}}}, {"01Y01Q": {}}),
        )

    assert result["files"] == ["total.png"]
    plotter_cls.return_value.plot_iconicity_distribution_scopes_by_age_group.assert_called_once()


def test_run_rated_export_returns_the_source_and_output(monkeypatch):
    calls = []
    monkeypatch.setattr(
        "src.gui.services.export_rated",
        lambda **kwargs: calls.append(kwargs),
    )

    result = run_rated_export(
        source_dir="quarterly",
        output_dir="rated",
        iconicity_csv="ratings.csv",
    )

    assert calls == [
        {
            "source_root": "quarterly",
            "output_root": "rated",
            "iconicity_csv": "ratings.csv",
        }
    ]
    assert result["outputs"] == {"source_dir": "quarterly", "output_dir": "rated"}
