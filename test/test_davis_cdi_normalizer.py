from src.corpus_normalizers.davis_cdi_normalizer import process_directory


def test_process_directory_flattens_wg_and_ws_into_each_child_folder(tmp_path):
    source_dir = tmp_path / "Davis-CDI"
    target_dir = tmp_path / "out"
    wg = source_dir / "CHAT" / "Cha" / "WG"
    ws = source_dir / "CHAT" / "Cha" / "WS"
    wg.mkdir(parents=True)
    ws.mkdir(parents=True)

    (wg / "1_03_01.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Davis-CDI|CHI|1;03.01|female|||Target_Child|||\n",
        encoding="utf-8",
    )
    (ws / "1_00_27.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Davis-CDI|CHI|1;00.27|female|||Target_Child|||\n",
        encoding="utf-8",
    )

    process_directory(str(source_dir), str(target_dir))

    names = sorted(path.name for path in (target_dir / "Cha").iterdir())
    assert names == ["1_00_27.cha", "1_03_01.cha"]

    stamped = (target_dir / "Cha" / "1_03_01.cha").read_text(encoding="utf-8")
    assert "@ChildName: Cha" in stamped
    assert "@ChildAge: 1 years 03 months 01 days" in stamped
