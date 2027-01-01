import csv
import json
from pathlib import Path

from src.data_io.grammatical_formatter import GrammaticalDataFormatter
from src.data_io.grammatical_corpus_processing import (
    collect_grammatical_categories,
    group_grammatical_corpus_by_age,
    group_grammatical_quarter,
    index_grammatical_transcripts,
    process_grammatical_data_with_formatter,
    run_grammatical_pipeline,
)
from src.data_io.reader import Reader
from src.quarterly_samples import GrammaticalCategoriesExporter, group_data_by_age
from src.quarterly_samples.rated_exporter import build_lema_count


def test_reader_extracts_morphological_utterances():
    content = """
*MOT:\tpull it up yoursel(f) ! \x15131_1537\x15
%mor:\tverb|pull-Fin-Imp-S pron|it-Prs-Acc-S3 adp|up pron|yourself-Prs-Acc-S2 !
*CHI:\t&=vocalize . \x1515320_16139\x15
*MOT:\they I'll point at you too . \x1513333_14830\x15
%mor:\tintj|hey pron|I-Prs-Nom-S1~aux|will-Fin-S verb|point-Inf-S adp|at pron|you-Prs-Acc-S2 adv|too .
""".strip()

    reader = Reader()
    utterances = reader._extract_morphological_utterances(content)

    assert len(utterances) == 2
    assert utterances[0]["speaker"] == "MOT"
    assert utterances[0]["tokens"][0]["category"] == "verb"
    assert utterances[0]["tokens"][0]["lemma"] == "pull"
    assert utterances[0]["tokens"][0]["attributes"] == ["Fin", "Imp", "S"]
    assert utterances[1]["tokens"][2]["category"] == "aux"
    assert utterances[1]["tokens"][2]["lemma"] == "will"


def test_grammatical_formatter_splits_children_and_adults(tmp_path):
    file_path = tmp_path / "sample.cha"
    file_path.write_text(
        """
@UTF8
@Languages:\teng
@ChildAge: 1 years 06 months 00 days
@ChildName: Kid
*MOT:\tpull it up ! \x15131_1537\x15
%mor:\tverb|pull-Fin-Imp-S pron|it-Prs-Acc-S3 adp|up !
*CHI:\tball . \x15131_1537\x15
%mor:\tnoun|ball .
""".strip(),
        encoding="utf-8",
    )

    formatter = GrammaticalDataFormatter()
    children_data, other_children_data, adults_data = formatter.format_cha_data_from(
        str(file_path)
    )

    assert children_data[1]["category"] == "noun"
    assert children_data[1]["lemma"] == "ball"
    assert len(other_children_data) == 0
    assert adults_data[1]["category"] == "verb"
    assert adults_data[1]["lemma"] == "pull"
    assert adults_data[2]["lemma"] == "it"
    assert formatter.last_mlu_stats["children"] == {
        "morpheme_count": 1,
        "utterance_count": 1,
    }
    assert formatter.last_mlu_stats["adults"] == {
        "morpheme_count": 3,
        "utterance_count": 1,
    }


def test_grammatical_formatter_separates_non_target_children(tmp_path):
    file_path = tmp_path / "sample_sibling.cha"
    file_path.write_text(
        """
@UTF8
@Languages:\teng
@Participants:\tCHI Target_Child, JEN Sister, MOT Mother
@ID:\teng|Bloom|CHI|2;00.10|male|TD||Target_Child|||
@ID:\teng|Bloom|JEN|||||Sister|||
@ID:\teng|Bloom|MOT||female|||Mother|||
@ChildAge: 2 years 00 months 10 days
@ChildName: Peter
*JEN:\tball . \x15131_1537\x15
%mor:\tnoun|ball .
*MOT:\tpull it up ! \x15131_1537\x15
%mor:\tverb|pull-Fin-Imp-S pron|it-Prs-Acc-S3 adp|up !
""".strip(),
        encoding="utf-8",
    )

    formatter = GrammaticalDataFormatter()
    children_data, other_children_data, adults_data = formatter.format_cha_data_from(
        str(file_path)
    )

    assert len(children_data) == 0
    assert len(other_children_data) == 1
    assert other_children_data[1]["speaker"] == "JEN"
    assert len(adults_data) == 3
    assert adults_data[1]["speaker"] == "MOT"


def test_grammatical_formatter_filters_selected_categories(tmp_path):
    file_path = tmp_path / "sample_filtered.cha"
    file_path.write_text(
        """
@UTF8
@Languages:\teng
@ChildAge: 1 years 06 months 00 days
@ChildName: Kid
*MOT:\tpull ball up ! \x15131_1537\x15
%mor:\tverb|pull-Fin-Imp-S noun|ball adp|up !
*CHI:\tball up . \x15131_1537\x15
%mor:\tnoun|ball adp|up .
""".strip(),
        encoding="utf-8",
    )

    formatter = GrammaticalDataFormatter(grammatical_categories=["noun"])
    children_data, other_children_data, adults_data = formatter.format_cha_data_from(
        str(file_path)
    )

    assert len(children_data) == 1
    assert children_data[1]["category"] == "noun"
    assert children_data[1]["lemma"] == "ball"
    assert len(other_children_data) == 0
    assert len(adults_data) == 1
    assert adults_data[1]["category"] == "noun"
    assert adults_data[1]["lemma"] == "ball"


def test_grammatical_formatter_returns_three_nones_for_missing_file():
    formatter = GrammaticalDataFormatter()

    assert formatter.format_cha_data_from("missing_file.cha") == (None, None, None)


def test_collect_grammatical_categories_returns_sorted_categories():
    corpus_data = {
        "Corpora_modified": {
            "Post": {
                "Lew": {
                    "files": [
                        {
                            "metadata": {
                                "morphological_utterances": [
                                    {
                                        "tokens": [
                                            {"category": "verb"},
                                            {"category": "noun"},
                                        ]
                                    },
                                    {"tokens": [{"category": "adj"}]},
                                ]
                            }
                        }
                    ]
                }
            }
        }
    }

    categories = collect_grammatical_categories(corpus_data)

    assert categories == ["adj", "noun", "verb"]


def test_process_grammatical_data_with_formatter_filters_categories(tmp_path):
    file_path = tmp_path / "sample_pipeline.cha"
    file_path.write_text(
        """
@UTF8
@Languages:\teng
@ChildAge: 1 years 06 months 00 days
@ChildName: Kid
*MOT:\tpull ball up ! \x15131_1537\x15
%mor:\tverb|pull-Fin-Imp-S noun|ball adp|up !
*CHI:\tball up . \x15131_1537\x15
%mor:\tnoun|ball adp|up .
""".strip(),
        encoding="utf-8",
    )

    corpus_data = {
        "Corpora_modified": {
            "Post": {
                "Lew": {
                    "files": [
                        {
                            "metadata": {
                                "file_path": str(file_path),
                                "child_age": "1 years 06 months 00 days",
                                "child_name": "Kid",
                            }
                        }
                    ]
                }
            }
        }
    }

    processed_data = process_grammatical_data_with_formatter(
        corpus_data, grammatical_categories=["noun"]
    )
    processed_file = processed_data["Corpora_modified"]["Post"]["Lew"]["files"][0]

    assert len(processed_file["children_data"]) == 1
    assert processed_file["children_data"][1]["category"] == "noun"
    assert processed_file["children_data"][1]["lemma"] == "ball"
    assert len(processed_file["other_children_data"]) == 0
    assert len(processed_file["adults_data"]) == 1
    assert processed_file["adults_data"][1]["category"] == "noun"
    assert processed_file["adults_data"][1]["lemma"] == "ball"


def test_process_grammatical_data_skips_unreadable_files():
    corpus_data = {
        "Corpora_modified": {
            "Post": {
                "Lew": {
                    "files": [
                        {
                            "metadata": {
                                "file_path": "missing_file.cha",
                                "child_age": "1 years 06 months 00 days",
                                "child_name": "Kid",
                            }
                        }
                    ]
                }
            }
        }
    }

    processed_data = process_grammatical_data_with_formatter(corpus_data)

    assert processed_data["Corpora_modified"]["Post"]["Lew"]["files"] == []


def test_run_grammatical_pipeline_exports_filtered_data(tmp_path):
    file_path = tmp_path / "sample_run_pipeline.cha"
    file_path.write_text(
        """
@UTF8
@Languages:\teng
@ChildAge: 1 years 06 months 00 days
@ChildName: Kid
*MOT:\tpull ball up ! \x15131_1537\x15
%mor:\tverb|pull-Fin-Imp-S noun|ball adp|up !
*CHI:\tball up . \x15131_1537\x15
%mor:\tnoun|ball adp|up .
""".strip(),
        encoding="utf-8",
    )

    corpus_data = {
        "Corpora_modified": {
            "Post": {
                "Lew": {
                    "files": [
                        {
                            "metadata": {
                                "file_path": str(file_path),
                                "child_age": "1 years 06 months 00 days",
                                "child_name": "Kid",
                            }
                        }
                    ]
                }
            }
        }
    }

    result = run_grammatical_pipeline(
        corpus_data,
        output_dir=str(tmp_path / "quarterly_grammatical_categories"),
        grammatical_categories=["noun"],
    )

    grouped_quarter = result["grouped_data"]["01Y02Q"]
    children_raw_json = Path(result["outputs"]["children"]["Raw"]["01Y02Q"]["json"])
    adults_raw_json = Path(result["outputs"]["adults"]["Raw"]["01Y02Q"]["json"])
    children_payload = json.loads(children_raw_json.read_text(encoding="utf-8"))
    adults_payload = json.loads(adults_raw_json.read_text(encoding="utf-8"))
    word_count_json = Path(
        result["outputs"]["children"]["WordCount"]["01Y02Q"]["json"]
    )
    word_count_payload = json.loads(word_count_json.read_text(encoding="utf-8"))

    assert grouped_quarter["children_data"] == {}
    assert grouped_quarter["other_children_data"] == {}
    assert grouped_quarter["adults_data"] == {}
    assert children_payload["total_rows"] == 1
    assert adults_payload["total_rows"] == 1
    assert "processed_data" not in result
    assert "Raw" in result["outputs"]["children"]
    assert word_count_payload["MLU_index"] == 2.0
    assert word_count_payload["mlu_morpheme_count"] == 2
    assert word_count_payload["mlu_utterance_count"] == 1


def test_streaming_group_matches_process_then_group(tmp_path):
    file_path = tmp_path / "sample_stream.cha"
    file_path.write_text(
        """
@UTF8
@Languages:\teng
@ChildAge: 1 years 06 months 00 days
@ChildName: Kid
*MOT:\tpull ball up ! \x15131_1537\x15
%mor:\tverb|pull-Fin-Imp-S noun|ball adp|up !
*CHI:\tball up . \x15131_1537\x15
%mor:\tnoun|ball adp|up .
""".strip(),
        encoding="utf-8",
    )

    corpus_data = {
        "Corpora_modified": {
            "Post": {
                "Lew": {
                    "files": [
                        {
                            "metadata": {
                                "file_path": str(file_path),
                                "child_age": "1 years 06 months 00 days",
                                "child_name": "Kid",
                            }
                        }
                    ]
                }
            }
        }
    }

    processed_data = process_grammatical_data_with_formatter(
        corpus_data, grammatical_categories=["noun"]
    )
    grouped_from_tree = group_data_by_age(processed_data, release_source=True)
    grouped_from_stream = group_grammatical_corpus_by_age(
        corpus_data, grammatical_categories=["noun"]
    )

    assert grouped_from_stream["01Y02Q"]["children_data"] == grouped_from_tree[
        "01Y02Q"
    ]["children_data"]
    assert grouped_from_stream["01Y02Q"]["adults_data"] == grouped_from_tree[
        "01Y02Q"
    ]["adults_data"]
    assert grouped_from_stream["01Y02Q"]["mlu_stats"] == grouped_from_tree["01Y02Q"][
        "mlu_stats"
    ]


def test_group_grammatical_quarter_keeps_only_the_requested_quarter(tmp_path):
    first_path = tmp_path / "first.cha"
    second_path = tmp_path / "second.cha"
    first_path.write_text(
        """
@UTF8
@Languages:\teng
@ChildAge: 1 years 06 months 00 days
@ChildName: Kid
*CHI:\tball . \x15131_1537\x15
%mor:\tnoun|ball .
""".strip(),
        encoding="utf-8",
    )
    second_path.write_text(
        """
@UTF8
@Languages:\teng
@ChildAge: 2 years 01 months 00 days
@ChildName: Kid
*CHI:\tdoggie . \x15131_1537\x15
%mor:\tnoun|doggie .
""".strip(),
        encoding="utf-8",
    )

    corpus_data = {
        "Corpora_modified": {
            "Post": {
                "Lew": {
                    "files": [
                        {"metadata": {"file_path": str(first_path)}},
                        {"metadata": {"file_path": str(second_path)}},
                    ]
                }
            }
        }
    }

    indexed_files, quarters = index_grammatical_transcripts(corpus_data)
    grouped = group_grammatical_quarter(indexed_files, "01Y02Q")

    assert quarters == ["01Y02Q", "02Y01Q"]
    assert list(grouped) == ["01Y02Q"]
    assert grouped["01Y02Q"]["children_data"]["1"]["lemma"] == "ball"
    assert "02Y01Q" not in grouped


def test_grammatical_exporter_exports_grouped_rows(tmp_path):
    processed_data = {
        "Corpora_modified": {
            "Post": {
                "Lew": {
                    "files": [
                        {
                            "metadata": {
                                "file_path": "Corpora_modified/Post/Lew/a.cha",
                                "child_age": "1 years 06 months 00 days",
                                "child_name": "Lew",
                            },
                            "children_data": {
                                "1": {
                                    "category": "noun",
                                    "lemma": "ball",
                                    "attributes": [],
                                    "raw_token": "noun|ball",
                                }
                            },
                            "other_children_data": {},
                            "adults_data": {
                                "1": {
                                    "category": "verb",
                                    "lemma": "pull",
                                    "attributes": ["Fin", "Imp", "S"],
                                    "raw_token": "verb|pull-Fin-Imp-S",
                                },
                                "2": {
                                    "category": "verb",
                                    "lemma": "pull",
                                    "attributes": ["Fin", "Imp", "S"],
                                    "raw_token": "verb|pull-Fin-Imp-S",
                                }
                            },
                        }
                    ]
                },
                "Juan": {
                    "files": [
                        {
                            "metadata": {
                                "file_path": "Corpora_modified/Post/Juan/b.cha",
                                "child_age": "1 years 06 months 15 days",
                                "child_name": "Juan",
                            },
                            "children_data": {},
                            "other_children_data": {},
                            "adults_data": {
                                "1": {
                                    "category": "verb",
                                    "lemma": "pull",
                                    "attributes": ["Fin", "Imp", "S"],
                                    "raw_token": "verb|pull-Fin-Imp-S",
                                }
                            },
                        }
                    ]
                }
            }
        }
    }

    grouped = group_data_by_age(processed_data)
    outputs = GrammaticalCategoriesExporter(
        output_dir=str(tmp_path / "quarterly_grammatical_categories")
    ).export(grouped, release_quarters=True)

    assert grouped["01Y02Q"]["children_data"] == {}
    assert grouped["01Y02Q"]["adults_data"] == {}

    adults_json = Path(outputs["adults"]["Raw"]["01Y02Q"]["json"])
    adults_csv = Path(outputs["adults"]["Raw"]["01Y02Q"]["csv"])
    adults_additional_data_csv = Path(
        outputs["adults"]["Raw"]["01Y02Q"]["additional_data_csv"]
    )
    raw_summary_csv = Path(outputs["adults"]["Raw"]["summary"])
    word_count_json = Path(outputs["adults"]["WordCount"]["01Y02Q"]["json"])
    word_count_csv = Path(outputs["adults"]["WordCount"]["01Y02Q"]["csv"])
    word_count_additional_data_csv = Path(
        outputs["adults"]["WordCount"]["01Y02Q"]["additional_data_csv"]
    )
    word_count_summary_csv = Path(outputs["adults"]["WordCount"]["summary"])

    payload = json.loads(adults_json.read_text(encoding="utf-8"))
    rows = list(csv.DictReader(adults_csv.open(encoding="utf-8")))
    additional_data = list(
        csv.DictReader(adults_additional_data_csv.open(encoding="utf-8"))
    )
    raw_summary = list(csv.DictReader(raw_summary_csv.open(encoding="utf-8")))
    word_count_payload = json.loads(word_count_json.read_text(encoding="utf-8"))
    word_count_rows = list(csv.DictReader(word_count_csv.open(encoding="utf-8")))
    word_count_additional_data = list(
        csv.DictReader(word_count_additional_data_csv.open(encoding="utf-8"))
    )
    word_count_summary = list(
        csv.DictReader(word_count_summary_csv.open(encoding="utf-8"))
    )

    assert payload["total_rows"] == 3
    assert payload["rows"][0]["id"] == 1
    assert payload["rows"][0]["category"] == "verb"
    assert payload["rows"][0]["lemma"] == "pull"
    assert payload["rows"][0]["attributes"] == ["Fin", "Imp", "S"]
    assert payload["rows"][0]["child_name"] == "Lew"
    assert payload["rows"][0]["file_path"] == "Corpora_modified/Post/Lew/a.cha"
    assert rows[0]["id"] == "1"
    assert rows[0]["raw_token"] == "verb|pull-Fin-Imp-S"
    assert rows[0]["attributes"] == "Fin|Imp|S"
    assert rows[0]["child_name"] == "Lew"
    assert rows[0]["file_path"] == "Corpora_modified/Post/Lew/a.cha"
    assert additional_data[0]["quarter"] == "01Y02Q"
    assert additional_data[0]["speaker_group"] == "adults"
    assert additional_data[0]["total_rows"] == "3"
    assert raw_summary[0]["quarter"] == "01Y02Q"
    assert word_count_payload["total_lemma_entries"] == 1
    assert word_count_payload["total_occurrences"] == 3
    assert word_count_payload["lemma_entries"][0]["id"] == 1
    assert word_count_payload["lemma_entries"][0]["count"] == 3
    assert word_count_payload["lemma_entries"][0]["counts_by_child"] == {
        "Lew": 2,
        "Juan": 1,
    }
    assert word_count_rows[0]["id"] == "1"
    assert word_count_rows[0]["count"] == "3"
    assert word_count_rows[0]["attributes"] == "Fin|Imp|S"
    assert json.loads(word_count_rows[0]["counts_by_child"]) == {
        "Lew": 2,
        "Juan": 1,
    }
    assert word_count_additional_data[0]["quarter"] == "01Y02Q"
    assert word_count_additional_data[0]["speaker_group"] == "adults"
    assert word_count_additional_data[0]["total_lemma_entries"] == "1"
    assert word_count_additional_data[0]["total_occurrences"] == "3"
    assert word_count_summary[0]["unique_lemma_entries"] == "1"
    assert word_count_summary[0]["total_occurrences"] == "3"


def test_lema_count_preserves_mlu_metadata():
    source = {
        "quarter": "01Y02Q",
        "speaker_group": "children",
        "total_lemma_entries": 1,
        "total_occurrences": 2,
        "MLU_index": 2.5,
        "mlu_morpheme_count": 5,
        "mlu_utterance_count": 2,
        "lemma_entries": [
            {
                "quarter": "01Y02Q",
                "speaker_group": "children",
                "category": "noun",
                "lemma": "ball",
                "attributes": [],
                "raw_token": "noun|ball",
                "count": 2,
                "counts_by_child": {"Kid": 2},
            }
        ],
    }

    payload = build_lema_count(source, ratings={})

    assert payload["MLU_index"] == 2.5
    assert payload["mlu_morpheme_count"] == 5
    assert payload["mlu_utterance_count"] == 2
