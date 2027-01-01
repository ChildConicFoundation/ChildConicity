import csv
import gc
import json
from collections import Counter, defaultdict
from pathlib import Path


class GrammaticalCategoriesExporter:
    """
    Exports grammatical categories grouped by quarter without applying filtering.
    """

    def __init__(self, output_dir="quarterly_grammatical_categories"):
        self.output_dir = Path(output_dir)

    def export(self, grouped_data, release_quarters=False):
        self.begin_export()
        for quarter, quarter_data in sorted(grouped_data.items()):
            self.export_quarter(
                quarter,
                quarter_data,
                release_quarter=release_quarters,
            )
        return self.finish_export()

    def begin_export(self):
        self._speaker_groups = ("adults", "children", "other_children")
        self._outputs = {
            "adults": {"Raw": {}, "WordCount": {}},
            "children": {"Raw": {}, "WordCount": {}},
            "other_children": {"Raw": {}, "WordCount": {}},
        }
        self._export_dirs = {}
        self._raw_summary_rows = {
            speaker_group: [] for speaker_group in self._speaker_groups
        }
        self._word_count_summary_rows = {
            speaker_group: [] for speaker_group in self._speaker_groups
        }

        for speaker_group in self._speaker_groups:
            group_dir = self.output_dir / speaker_group
            group_dir.mkdir(parents=True, exist_ok=True)
            self._clear_previous_exports(group_dir)
            raw_dir = group_dir / "Raw"
            word_count_dir = group_dir / "WordCount"
            raw_dir.mkdir(parents=True, exist_ok=True)
            word_count_dir.mkdir(parents=True, exist_ok=True)
            self._export_dirs[speaker_group] = {
                "raw": raw_dir,
                "word_count": word_count_dir,
            }

    def export_quarter(self, quarter, quarter_data, release_quarter=False):
        from src.quarterly_samples.grouping import release_grouped_quarter_rows

        for speaker_group in self._speaker_groups:
            self._export_quarter_speaker_group(
                quarter,
                quarter_data,
                speaker_group,
                self._export_dirs[speaker_group],
                self._outputs,
                self._raw_summary_rows[speaker_group],
                self._word_count_summary_rows[speaker_group],
            )
            if release_quarter:
                entries = quarter_data.get(f"{speaker_group}_data")
                if isinstance(entries, dict):
                    entries.clear()

        if release_quarter:
            release_grouped_quarter_rows(quarter_data)
            gc.collect()

    def finish_export(self):
        for speaker_group in self._speaker_groups:
            raw_dir = self._export_dirs[speaker_group]["raw"]
            word_count_dir = self._export_dirs[speaker_group]["word_count"]
            raw_summary_path = raw_dir / "summary.csv"
            self._write_summary_csv(
                raw_summary_path, self._raw_summary_rows[speaker_group]
            )
            self._outputs[speaker_group]["Raw"]["summary"] = str(raw_summary_path)

            word_count_summary_path = word_count_dir / "summary.csv"
            self._write_word_count_summary_csv(
                word_count_summary_path,
                self._word_count_summary_rows[speaker_group],
            )
            self._outputs[speaker_group]["WordCount"]["summary"] = str(
                word_count_summary_path
            )

        return self._outputs

    def _export_quarter_speaker_group(
        self,
        quarter,
        quarter_data,
        speaker_group,
        export_dirs,
        outputs,
        raw_summary_rows,
        word_count_summary_rows,
    ):
        data_key = f"{speaker_group}_data"
        rows = self._build_rows(
            quarter,
            speaker_group,
            quarter_data.get(data_key, {}),
        )
        mlu_payload = self._build_mlu_payload(quarter_data, speaker_group)
        payload = {
            "quarter": quarter,
            "speaker_group": speaker_group,
            "total_rows": len(rows),
            **mlu_payload,
            "rows": rows,
        }

        raw_dir = export_dirs["raw"]
        word_count_dir = export_dirs["word_count"]
        json_path = raw_dir / f"{quarter}.json"
        csv_path = raw_dir / f"{quarter}.csv"
        additional_data_path = raw_dir / f"{quarter}_additional_data.csv"
        self._write_json(json_path, payload)
        self._write_csv(csv_path, rows)
        self._write_additional_data_csv(additional_data_path, payload)

        outputs[speaker_group]["Raw"][quarter] = {
            "json": str(json_path),
            "csv": str(csv_path),
            "additional_data_csv": str(additional_data_path),
        }
        raw_summary_rows.append(
            {
                "quarter": quarter,
                "speaker_group": speaker_group,
                "total_rows": len(rows),
                **mlu_payload,
            }
        )

        word_count_payload = self.build_word_count_payload(payload)
        del rows
        del payload
        word_count_json_path = word_count_dir / f"{quarter}.json"
        word_count_csv_path = word_count_dir / f"{quarter}.csv"
        word_count_additional_data_path = (
            word_count_dir / f"{quarter}_additional_data.csv"
        )
        self._write_json(word_count_json_path, word_count_payload)
        self._write_word_count_csv(
            word_count_csv_path, word_count_payload["lemma_entries"]
        )
        self._write_additional_data_csv(
            word_count_additional_data_path, word_count_payload
        )

        outputs[speaker_group]["WordCount"][quarter] = {
            "json": str(word_count_json_path),
            "csv": str(word_count_csv_path),
            "additional_data_csv": str(word_count_additional_data_path),
        }
        word_count_summary_rows.append(
            {
                "quarter": quarter,
                "speaker_group": speaker_group,
                "unique_lemma_entries": word_count_payload[
                    "total_lemma_entries"
                ],
                "total_occurrences": word_count_payload["total_occurrences"],
                "MLU_index": word_count_payload["MLU_index"],
                "mlu_morpheme_count": word_count_payload[
                    "mlu_morpheme_count"
                ],
                "mlu_utterance_count": word_count_payload[
                    "mlu_utterance_count"
                ],
            }
        )

    def _build_rows(self, quarter, speaker_group, entries):
        rows = []
        for index, entry in enumerate(entries.values(), start=1):
            rows.append(
                {
                    "quarter": quarter,
                    "speaker_group": speaker_group,
                    "id": index,
                    "category": entry.get("category", ""),
                    "lemma": entry.get("lemma", ""),
                    "attributes": entry.get("attributes", []),
                    "raw_token": entry.get("raw_token", ""),
                    "utterance_id": entry.get("utterance_id", ""),
                    "utterance_morpheme_count": entry.get(
                        "utterance_morpheme_count", ""
                    ),
                    "child_name": entry.get("child_name", "N/A"),
                    "file_path": entry.get("file_path", ""),
                }
            )
        return rows

    def _build_csv_rows(self, rows, fieldnames):
        csv_rows = []
        for row in rows:
            csv_row = {}
            for fieldname in fieldnames:
                value = row.get(fieldname, "")
                if fieldname == "attributes":
                    value = "|".join(value)
                elif isinstance(value, (dict, list)):
                    value = json.dumps(value, ensure_ascii=False)
                csv_row[fieldname] = value
            csv_rows.append(csv_row)
        return csv_rows

    def build_word_count_payload_from_json(self, json_path):
        with open(json_path, "r", encoding="utf-8") as file:
            payload = json.load(file)

        return self.build_word_count_payload(payload)

    def build_word_count_payload(self, payload):
        counter = Counter()
        child_counters = defaultdict(Counter)
        for row in payload.get("rows", []):
            attributes = tuple(row.get("attributes", []))
            counter_key = (
                row.get("category", ""),
                row.get("lemma", ""),
                attributes,
                row.get("raw_token", ""),
            )
            counter[counter_key] += 1

            child_name = row.get("child_name", "").strip()
            if child_name:
                child_counters[counter_key][child_name] += 1

        counted_rows = []
        for index, ((category, lemma, attributes, raw_token), count) in enumerate(
            sorted(counter.items(), key=lambda item: (-item[1], item[0][0], item[0][1])),
            start=1,
        ):
            counts_by_child = {
                child_name: child_count
                for child_name, child_count in sorted(
                    child_counters[(category, lemma, attributes, raw_token)].items(),
                    key=lambda item: (-item[1], item[0]),
                )
            }
            counted_rows.append(
                {
                    "quarter": payload.get("quarter", ""),
                    "speaker_group": payload.get("speaker_group", ""),
                    "id": index,
                    "category": category,
                    "lemma": lemma,
                    "attributes": list(attributes),
                    "raw_token": raw_token,
                    "count": count,
                    "counts_by_child": counts_by_child,
                }
            )

        return {
            "quarter": payload.get("quarter", ""),
            "speaker_group": payload.get("speaker_group", ""),
            "total_lemma_entries": len(counted_rows),
            "total_occurrences": sum(counter.values()),
            "MLU_index": payload.get("MLU_index"),
            "mlu_morpheme_count": payload.get("mlu_morpheme_count", 0),
            "mlu_utterance_count": payload.get("mlu_utterance_count", 0),
            "lemma_entries": counted_rows,
        }

    def _build_mlu_payload(self, quarter_data, speaker_group):
        group_stats = quarter_data.get("mlu_stats", {}).get(speaker_group, {})
        morpheme_count = group_stats.get("morpheme_count", 0)
        utterance_count = group_stats.get("utterance_count", 0)
        mlu_index = None
        if utterance_count:
            mlu_index = round(morpheme_count / utterance_count, 4)

        return {
            "MLU_index": mlu_index,
            "mlu_morpheme_count": morpheme_count,
            "mlu_utterance_count": utterance_count,
        }

    def _write_json(self, file_path, payload):
        with open(file_path, "w", encoding="utf-8") as file:
            json.dump(payload, file, ensure_ascii=False, indent=2)

    def _write_csv(self, file_path, rows):
        fieldnames = [
            "quarter",
            "speaker_group",
            "id",
            "category",
            "lemma",
            "attributes",
            "raw_token",
            "utterance_id",
            "utterance_morpheme_count",
            "child_name",
            "file_path",
        ]
        csv_rows = self._build_csv_rows(rows, fieldnames)
        with open(file_path, "w", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(csv_rows)

    def _write_summary_csv(self, file_path, rows):
        fieldnames = [
            "quarter",
            "speaker_group",
            "total_rows",
            "MLU_index",
            "mlu_morpheme_count",
            "mlu_utterance_count",
        ]
        with open(file_path, "w", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)

    def _write_word_count_csv(self, file_path, rows):
        fieldnames = [
            "quarter",
            "speaker_group",
            "id",
            "category",
            "lemma",
            "attributes",
            "raw_token",
            "count",
            "counts_by_child",
        ]
        csv_rows = self._build_csv_rows(rows, fieldnames)
        with open(file_path, "w", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(csv_rows)

    def _write_additional_data_csv(self, file_path, payload):
        fieldnames = [
            "quarter",
            "speaker_group",
            "total_rows",
            "total_lemma_entries",
            "total_occurrences",
            "MLU_index",
            "mlu_morpheme_count",
            "mlu_utterance_count",
        ]
        row = {fieldname: payload.get(fieldname, "") for fieldname in fieldnames}
        with open(file_path, "w", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerow(row)

    def _write_word_count_summary_csv(self, file_path, rows):
        fieldnames = [
            "quarter",
            "speaker_group",
            "unique_lemma_entries",
            "total_occurrences",
            "MLU_index",
            "mlu_morpheme_count",
            "mlu_utterance_count",
        ]
        with open(file_path, "w", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)

    def _clear_previous_exports(self, group_dir):
        for child in group_dir.iterdir():
            if child.is_file() and child.suffix in {".csv", ".json"}:
                child.unlink()

        for subdir_name in ("Raw", "WordCount"):
            subdir = group_dir / subdir_name
            if not subdir.exists():
                continue

            for child in subdir.iterdir():
                if child.is_file() and child.suffix in {".csv", ".json"}:
                    child.unlink()
