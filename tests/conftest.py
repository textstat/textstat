from pathlib import Path

import pytest
import toml

TEXTS = Path(__file__).parent / "texts"


def load_texts(pattern: str = "*/*.toml") -> list:
    """Every text in tests/texts/<language>/, as pytest parameters."""
    return [
        pytest.param(
            {**toml.load(path), "language": path.parent.name},
            id=f"{path.parent.name}-{path.stem}",
        )
        for path in sorted(TEXTS.glob(pattern))
    ]


@pytest.fixture(params=load_texts("en/*.toml"))
def test_text(request):
    yield request.param


@pytest.fixture
def test_text_file(test_text, tmp_path):
    tmp_file: Path = tmp_path / f"{test_text['meta']['title']}.txt"
    tmp_file.write_text(test_text["text"], encoding="utf-8")
    yield tmp_file
