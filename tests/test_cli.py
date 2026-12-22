import io
import json

import pytest

from textstat.cli import run


@pytest.fixture
def file(tmp_path):
    path = tmp_path / "some_text.txt"
    path.write_text("The cat sat. The dog sat.", encoding="utf-8")
    return str(path)


def test_file(file, capsys):
    assert run([file]) == 0

    lines = capsys.readouterr().out.splitlines()
    assert lines[:3] == [file, "Word count: 6", "Sentence count: 2"]
    assert "Flesch reading ease: 119.19" in lines


def test_large_numbers_have_separators(tmp_path, capsys):
    path = tmp_path / "long.txt"
    path.write_text("word " * 1234)

    run([str(path), "-f", "lix"])

    assert "Word count: 1,234" in capsys.readouterr().out


def test_standard_input(monkeypatch, capsys):
    monkeypatch.setattr("sys.stdin", io.StringIO("One two."))

    assert run([]) == 0
    assert capsys.readouterr().out.startswith("-\nWord count: 2\n")


def test_json(file, capsys):
    assert run([file, "--json", "-f", "lix", "-f", "rix"]) == 0

    result = json.loads(capsys.readouterr().out)[file]
    assert result["statistics"]["word_count"] == 6
    assert result["formulas"] == {"lix": 3.0, "rix": 0.0}


def test_language(file, capsys):
    assert run([file, "--lang", "es", "-f", "fernandez_huerta"]) == 0
    assert "Fernandez huerta:" in capsys.readouterr().out


def test_list(capsys):
    assert run(["--list", "--lang", "pl"]) == 0
    assert capsys.readouterr().out.split() == ["gunning_fog", "lix", "rix"]


def test_cite(capsys):
    assert run(["--cite", "apa", "-f", "smog", "-f", "smog_grade"]) == 0

    # Both formulas are from the same paper
    assert capsys.readouterr().out.count("SMOG Grading") == 1


def test_unknown_formula(file, capsys):
    with pytest.raises(SystemExit) as error:
        run([file, "--lang", "de", "-f", "smog"])

    assert error.value.code == 2
    assert "wiener_sachtextformel" in capsys.readouterr().err


def test_missing_file_does_not_stop_the_others(file, capsys):
    assert run(["missing.txt", file]) == 1

    output = capsys.readouterr()
    assert "missing.txt" in output.err
    assert "Word count: 6" in output.out


def test_warnings_are_printed_once(file, capsys):
    run([file])

    assert capsys.readouterr().err.count("30 sentences") == 1
