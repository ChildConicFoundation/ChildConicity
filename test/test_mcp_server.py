import asyncio
import gc
import json
import os
import sys

import pytest

pytest.importorskip("mcp", reason="needs the optional mcp extra")

from mcp import Client, StdioServerParameters, stdio_client

from src.mcp_server import mcp_pipeline
from src.mcp_server.server import build_server

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture(autouse=True)
def release_tk_objects_from_gui_tests():
    """Free leftover Tk variables here, on the main thread.

    Tools run in a worker thread and the analysis calls gc.collect(). Tk blocks
    forever when that collection destroys its variables outside the main thread.
    """
    gc.collect()


def call_tool(name, **arguments):
    async def session():
        async with Client(build_server()) as client:
            return await client.call_tool(name, arguments)

    return asyncio.run(session())


def error_text(result):
    assert result.is_error
    return result.content[0].text


def test_stdio_client_can_list_and_call_check_preconditions(tmp_path):
    async def session():
        server = StdioServerParameters(
            command=sys.executable,
            args=["-m", "src.mcp_server"],
            cwd=PROJECT_ROOT,
        )
        async with Client(stdio_client(server), read_timeout_seconds=60) as client:
            tools = await client.list_tools()
            report = await client.call_tool(
                "check_preconditions", {"project_root": str(tmp_path)}
            )
            return [tool.name for tool in tools.tools], report

    names, report = asyncio.run(session())

    assert "check_preconditions" in names
    assert not report.is_error
    assert report.structured_content["project_root"] == str(tmp_path.resolve())
    assert report.structured_content["ready_for"]["types"] is False


def test_list_corpora_returns_the_processed_folders(tmp_path):
    for name in ("Post", "Brent"):
        (tmp_path / "Corpora_modified" / name).mkdir(parents=True)

    result = call_tool("list_corpora", project_root=str(tmp_path))

    assert not result.is_error
    assert result.structured_content == {
        "processed_root": str(tmp_path / "Corpora_modified"),
        "corpora": ["Brent", "Post"],
    }


def test_missing_folders_are_named_in_the_error(tmp_path):
    missing_root = tmp_path / "nowhere"

    assert str(tmp_path / "Corpora_modified") in error_text(
        call_tool("list_corpora", project_root=str(tmp_path))
    )
    assert f"Project root not found: {missing_root}" in error_text(
        call_tool("list_corpora", project_root=str(missing_root))
    )


def test_download_iconicity_ratings_uses_the_existing_downloader(
    tmp_path, monkeypatch, capsys
):
    calls = []

    def fake_download(**kwargs):
        calls.append(kwargs)
        print("downloading ratings")
        return True

    monkeypatch.setattr(mcp_pipeline, "run_ratings_download", fake_download)
    path = str(tmp_path / "iconicity_ratings" / "iconicity_ratings_cleaned.csv")

    result = call_tool(
        "download_iconicity_ratings", project_root=str(tmp_path), force=True
    )

    assert result.structured_content == {"path": path, "downloaded": True}
    assert calls == [{"output_path": path, "force": True}]
    captured = capsys.readouterr()
    assert "downloading ratings" not in captured.out
    assert "downloading ratings" in captured.err


def test_existing_ratings_are_kept_without_force(tmp_path):
    ratings = tmp_path / "iconicity_ratings" / "iconicity_ratings_cleaned.csv"
    ratings.parent.mkdir()
    ratings.write_text("mine", encoding="utf-8")

    result = call_tool("download_iconicity_ratings", project_root=str(tmp_path))

    assert result.structured_content["downloaded"] is False
    assert ratings.read_text(encoding="utf-8") == "mine"


@pytest.fixture
def talkbank_credentials(monkeypatch):
    monkeypatch.setenv("CHILDCONICITY_TALKBANK_USER", "me@example.com")
    monkeypatch.setenv("CHILDCONICITY_TALKBANK_PASSWORD", "secret")


def test_download_corpora_reads_credentials_from_the_environment(
    tmp_path, monkeypatch, talkbank_credentials
):
    calls = []

    def fake_run(**kwargs):
        calls.append(kwargs)
        print("  [Bloom] ERROR: too slow")
        return ["Bloom"]

    monkeypatch.setattr(mcp_pipeline, "run_corpora_download", fake_run)

    result = call_tool(
        "download_corpora", project_root=str(tmp_path), corpora=["Brent", "Bloom"]
    )

    assert result.structured_content == {
        "output_dir": str(tmp_path / "Corpora"),
        "not_downloaded": ["Bloom"],
    }
    assert calls == [
        {
            "email": "me@example.com",
            "password": "secret",
            "corpora_filter": ["Brent", "Bloom"],
            "output_dir": str(tmp_path / "Corpora"),
            "force": False,
        }
    ]


def test_download_corpora_without_credentials_names_the_variables(
    tmp_path, monkeypatch
):
    monkeypatch.delenv("CHILDCONICITY_TALKBANK_USER", raising=False)
    monkeypatch.delenv("CHILDCONICITY_TALKBANK_PASSWORD", raising=False)

    message = error_text(call_tool("download_corpora", project_root=str(tmp_path)))

    assert "CHILDCONICITY_TALKBANK_USER" in message
    assert "CHILDCONICITY_TALKBANK_PASSWORD" in message


def test_rejected_talkbank_login_is_an_error(
    tmp_path, monkeypatch, talkbank_credentials
):
    def reject(*args, **kwargs):
        raise PermissionError("Authentication error: wrong password")

    monkeypatch.setattr("src.cli.download_corpora.login_and_get_cookies", reject)

    message = error_text(call_tool("download_corpora", project_root=str(tmp_path)))

    assert "Authentication error: wrong password" in message


def test_normalize_corpora_runs_the_existing_initializer(tmp_path, monkeypatch):
    initializer = "src.corpus_initialization.initializer"
    normalized = []
    monkeypatch.setattr(f"{initializer}.SUPPORTED_CORPORA", ("Bates", "Brent"))
    monkeypatch.setattr(
        f"{initializer}.normalize",
        lambda name, source, target: normalized.append((name, source)),
    )
    (tmp_path / "Corpora").mkdir()

    result = call_tool("normalize_corpora", project_root=str(tmp_path))

    assert result.structured_content == {
        "processed_root": str(tmp_path / "Corpora_modified"),
        "corpora": ["Bates", "Brent"],
    }
    assert normalized == [
        ("Bates", str(tmp_path / "Corpora" / "Bates")),
        ("Brent", str(tmp_path / "Corpora" / "Brent")),
    ]


def test_normalize_corpora_names_what_is_missing(tmp_path):
    source = tmp_path / "Corpora"
    assert f"Original corpora folder not found: {source}" in error_text(
        call_tool("normalize_corpora", project_root=str(tmp_path))
    )

    source.mkdir()
    assert str(source / "ACAD") in error_text(
        call_tool("normalize_corpora", project_root=str(tmp_path))
    )


TRANSCRIPT = """@UTF8
@Languages:\teng
@ChildAge: 1 years 06 months 00 days
@ChildName: Kid
*MOT:\tpull ball up ! \x15131_1537\x15
%mor:\tverb|pull-Fin-Imp-S noun|ball adp|up !
*CHI:\tball up . \x15131_1537\x15
%mor:\tnoun|ball adp|up .
"""


@pytest.fixture
def analysis_project(tmp_path):
    child = tmp_path / "Corpora_modified" / "Post" / "Lew"
    child.mkdir(parents=True)
    (child / "session.cha").write_text(TRANSCRIPT, encoding="utf-8")
    return tmp_path


def read_json(path):
    with open(path, encoding="utf-8") as file:
        return json.load(file)


def test_analyze_types_exports_and_lists_its_files(analysis_project):
    result = call_tool(
        "analyze_types",
        project_root=str(analysis_project),
        corpora=["Post"],
        categories=["noun"],
    )

    assert not result.is_error
    assert result.structured_content == {
        "output_dir": str(analysis_project / "quarterly_grammatical_categories"),
        "result_file": str(analysis_project / "types_result.json"),
    }
    outputs = read_json(result.structured_content["result_file"])["outputs"]
    children = read_json(outputs["children"]["Raw"]["01Y02Q"]["json"])
    assert children["total_rows"] == 1


def test_empty_selections_mean_everything(analysis_project):
    result = call_tool(
        "analyze_types", project_root=str(analysis_project), corpora=[], categories=[]
    )

    outputs = read_json(result.structured_content["result_file"])["outputs"]
    children = read_json(outputs["children"]["Raw"]["01Y02Q"]["json"])
    assert children["total_rows"] == 2


def test_analyze_types_rejects_missing_inputs_before_writing(analysis_project):
    message = error_text(
        call_tool(
            "analyze_types", project_root=str(analysis_project), corpora=["Brent"]
        )
    )

    assert "Brent" in message
    assert not (analysis_project / "quarterly_grammatical_categories").exists()

    empty = analysis_project / "empty"
    (empty / "Corpora_modified").mkdir(parents=True)
    assert "No processed corpora" in error_text(
        call_tool("analyze_types", project_root=str(empty))
    )


def test_export_rated_adds_ratings_to_the_types_export(analysis_project):
    root = str(analysis_project)
    ratings = analysis_project / "iconicity_ratings" / "iconicity_ratings_cleaned.csv"
    assert str(ratings) in error_text(call_tool("export_rated", project_root=root))

    ratings.parent.mkdir()
    ratings.write_text(
        "word,n_ratings,n,prop_known,rating,rating_sd\nball,10,10,1.0,3.5,1.2\n",
        encoding="utf-8",
    )
    assert "No types export" in error_text(call_tool("export_rated", project_root=root))

    assert not call_tool("analyze_types", project_root=root).is_error
    result = call_tool("export_rated", project_root=root)

    output_dir = analysis_project / "rated_quarterly_grammatical_categories"
    assert result.structured_content == {
        "output_dir": str(output_dir),
        "result_file": str(analysis_project / "rated_result.json"),
    }
    word_counts = [
        read_json(path)
        for path in (output_dir / "children" / "WordCount").glob("*.json")
    ]
    rated = {
        entry["lemma"]: entry["iconicity_rating"]
        for word_count in word_counts
        for entry in word_count["lemma_entries"]
    }
    assert rated == {"ball": 3.5, "up": None}
