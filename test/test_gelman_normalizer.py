from src.corpus_normalizers.gelman_normalizer import process_directory


def test_process_directory_prefixes_study_so_shared_stems_do_not_clash(tmp_path):
    source_dir = tmp_path / "Gelman"
    target_dir = tmp_path / "out"

    books = source_dir / "1998-Books" / "picturebook35"
    books.mkdir(parents=True)
    (books / "03.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Gelman|CHI|3;00.24|female|||Target_Child|||\n",
        encoding="utf-8",
    )

    gender = source_dir / "2004-Gender"
    gender.mkdir(parents=True)
    (gender / "03.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Gelman|CHI|2;10.07|male|||Target_Child|||\n",
        encoding="utf-8",
    )

    process_directory(str(source_dir), str(target_dir))

    books_out = (target_dir / "1998-Books_03" / "picturebook35.cha").read_text(
        encoding="utf-8"
    )
    assert "@ChildName: 1998-Books_03" in books_out
    assert "@ChildAge: 3 years 00 months 24 days" in books_out

    gender_out = (target_dir / "2004-Gender_03" / "03.cha").read_text(encoding="utf-8")
    assert "@ChildName: 2004-Gender_03" in gender_out
    assert "@ChildAge: 2 years 10 months 07 days" in gender_out
