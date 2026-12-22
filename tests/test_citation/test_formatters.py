"""Tests for citation formatters."""

from textwrap import dedent

import pytest

from textstat.citation import Citation
from textstat.citation.formatters import (
    APAFormatter,
    BibTeXFormatter,
    ChicagoFormatter,
    HarvardFormatter,
    MLAFormatter,
)
from textstat.citation.metadata import BookSource, JournalSource, WebSource


class TestHarvardFormatter:
    """Test Harvard citation style formatter."""

    def test_harvard_basic_journal_article(self):
        """Harvard formatter should format journal article correctly."""
        source = JournalSource(
            name="Journal of Applied Psychology", volume=32, issue=3, pages="221-232"
        )
        citation = Citation(
            authors=["Flesch, R."],
            title="A new readability yardstick",
            year=1948,
            source=source,
            doi="10.1037/h0057532",
        )

        result = HarvardFormatter().format(citation)

        expected = "Flesch, R. (1948). 'A new readability yardstick'. Journal of Applied Psychology, 32(3), pp. 221-232. doi:10.1037/h0057532."
        assert result == expected

    def test_harvard_with_volume_and_issue(self):
        """Harvard formatter should format volume(issue) correctly."""
        source = JournalSource(
            name="Journal of Applied Psychology", volume=32, issue=3, pages="221-232"
        )
        citation = Citation(
            authors=["Flesch, R."],
            title="A new readability yardstick",
            year=1948,
            source=source,
        )

        formatter = HarvardFormatter()
        result = formatter.format(citation)

        # Should contain volume(issue) format
        assert "32(3)" in result

    def test_harvard_without_issue(self):
        """Harvard formatter should handle missing issue."""
        source = JournalSource(
            name="Journal of Applied Psychology", volume=32, pages="221-232"
        )
        citation = Citation(
            authors=["Flesch, R."],
            title="A new readability yardstick",
            year=1948,
            source=source,
        )

        formatter = HarvardFormatter()
        result = formatter.format(citation)

        # Should not include issue number in parentheses
        expected = "Flesch, R. (1948). 'A new readability yardstick'. Journal of Applied Psychology, 32, pp. 221-232."
        assert result == expected

    def test_harvard_book_citation(self):
        """Harvard formatter should format book citation."""
        source = BookSource(publisher="McGraw-Hill")
        citation = Citation(
            authors=["Gunning, R."],
            title="Technique of clear writing",
            year=1952,
            source=source,
        )

        formatter = HarvardFormatter()
        result = formatter.format(citation)

        expected = "Gunning, R. (1952). 'Technique of clear writing'. McGraw-Hill."
        assert result == expected

    def test_harvard_ends_with_period(self):
        """Harvard citation should end with a period."""
        citation = Citation(
            authors=["Flesch, R."], title="A new readability yardstick", year=1948
        )

        formatter = HarvardFormatter()
        result = formatter.format(citation)

        assert result.endswith(".")


class TestAPAFormatter:
    """Test APA citation style formatter."""

    def test_apa_basic_journal_article(self):
        """APA formatter should format journal article correctly."""
        source = JournalSource(
            name="Journal of Applied Psychology", volume=32, issue=3, pages="221-232"
        )
        citation = Citation(
            authors=["Flesch, R."],
            title="A new readability yardstick",
            year=1948,
            source=source,
            doi="10.1037/h0057532",
        )

        formatter = APAFormatter()
        result = formatter.format(citation)

        expected = "Flesch, R. (1948). A new readability yardstick. Journal of Applied Psychology, 32(3), 221-232. https://doi.org/10.1037/h0057532"
        assert result == expected

    def test_apa_title_not_in_quotes(self):
        """APA titles should not be in quotes (unlike Harvard)."""
        source = JournalSource(name="Journal of Applied Psychology")
        citation = Citation(
            authors=["Flesch, R."],
            title="A new readability yardstick",
            year=1948,
            source=source,
        )

        formatter = APAFormatter()
        result = formatter.format(citation)

        # APA doesn't use quotes around article titles
        assert "'A new readability yardstick'" not in result
        assert "A new readability yardstick" in result

    def test_apa_doi_format(self):
        """APA should format DOI as URL."""
        citation = Citation(
            authors=["Flesch, R."],
            title="A new readability yardstick",
            year=1948,
            doi="10.1037/h0057532",
        )

        formatter = APAFormatter()
        result = formatter.format(citation)

        assert "https://doi.org/10.1037/h0057532" in result

    def test_apa_book_citation(self):
        """APA formatter should format book citation."""
        source = BookSource(publisher="McGraw-Hill")
        citation = Citation(
            authors=["Gunning, R."],
            title="Technique of clear writing",
            year=1952,
            source=source,
        )

        formatter = APAFormatter()
        result = formatter.format(citation)

        expected = "Gunning, R. (1952). Technique of clear writing. McGraw-Hill."
        assert result == expected


class TestMLAFormatter:
    """Test MLA citation style formatter."""

    def test_mla_basic_journal_article(self):
        """MLA formatter should format journal article correctly."""
        source = JournalSource(
            name="Journal of Applied Psychology", volume=32, issue=3, pages="221-232"
        )
        citation = Citation(
            authors=["Flesch, R."],
            title="A new readability yardstick",
            year=1948,
            source=source,
        )

        formatter = MLAFormatter()
        result = formatter.format(citation)

        expected = 'Flesch, R. "A New Readability Yardstick" Journal of Applied Psychology 32.3 (1948): 221-232.'
        assert result == expected

    def test_mla_title_in_quotes(self):
        """MLA article titles should be in quotes."""
        source = JournalSource(name="Journal of Applied Psychology")
        citation = Citation(
            authors=["Flesch, R."],
            title="A new readability yardstick",
            year=1948,
            source=source,
        )

        formatter = MLAFormatter()
        result = formatter.format(citation)

        # Title should be in quotes
        assert '"A New Readability Yardstick"' in result

    def test_mla_book_citation(self):
        """MLA formatter should format book citation."""
        source = BookSource(publisher="McGraw-Hill")
        citation = Citation(
            authors=["Gunning, R."],
            title="Technique of clear writing",
            year=1952,
            source=source,
        )

        formatter = MLAFormatter()
        result = formatter.format(citation)

        expected = 'Gunning, R. "Technique of Clear Writing" McGraw-Hill, 1952.'
        assert result == expected


class TestChicagoFormatter:
    """Test Chicago citation style formatter."""

    def test_chicago_basic_journal_article(self):
        """Chicago formatter should format journal article correctly."""
        source = JournalSource(
            name="Journal of Applied Psychology", volume=32, issue=3, pages="221-232"
        )
        citation = Citation(
            authors=["Flesch, R."],
            title="A new readability yardstick",
            year=1948,
            source=source,
        )

        formatter = ChicagoFormatter()
        result = formatter.format(citation)

        expected = 'Flesch, R. "A New Readability Yardstick" Journal of Applied Psychology 32, no. 3 (1948): 221-232.'
        assert result == expected

    def test_chicago_title_in_quotes(self):
        """Chicago article titles should be in quotes."""
        source = JournalSource(name="Journal of Applied Psychology")
        citation = Citation(
            authors=["Flesch, R."],
            title="A new readability yardstick",
            year=1948,
            source=source,
        )

        formatter = ChicagoFormatter()
        result = formatter.format(citation)

        # Title should be in quotes
        assert '"A New Readability Yardstick"' in result

    def test_chicago_issue_format(self):
        """Chicago should format issue as 'no. N'."""
        source = JournalSource(name="Journal of Applied Psychology", volume=32, issue=3)
        citation = Citation(
            authors=["Flesch, R."],
            title="A new readability yardstick",
            year=1948,
            source=source,
        )

        formatter = ChicagoFormatter()
        result = formatter.format(citation)

        assert "no. 3" in result


class TestBibTeXFormatter:
    """Test BibTeX formatter."""

    def test_bibtex_basic_structure(self):
        """BibTeX formatter should create valid BibTeX entry."""
        source = JournalSource(
            name="Journal of Applied Psychology", volume=32, issue=3, pages="221-232"
        )
        citation = Citation(
            authors=["Flesch, R."],
            title="A new readability yardstick",
            year=1948,
            source=source,
            doi="10.1037/h0057532",
        )

        formatter = BibTeXFormatter()
        result = formatter.format(citation)

        expected = """
        @article{flesch1948,
          author = {Flesch, R.},
          title = {A new readability yardstick},
          year = {1948},
          journal = {Journal of Applied Psychology},
          volume = {32},
          number = {3},
          pages = {221--232},
          doi = {10.1037/h0057532}
        }
        """
        assert result == dedent(expected).strip()

    def test_bibtex_citation_key(self):
        """BibTeX should generate citation key in format 'lastnameyear'."""
        citation = Citation(
            authors=["Flesch, R."], title="A new readability yardstick", year=1948
        )

        formatter = BibTeXFormatter()
        result = formatter.format(citation)

        # Should have a key like @article{flesch1948,
        assert "@article{flesch1948," in result

    def test_bibtex_book_type(self):
        """BibTeX formatter should use @book for books."""
        source = BookSource(publisher="McGraw-Hill")
        citation = Citation(
            authors=["Gunning, R."],
            title="Technique of clear writing",
            year=1952,
            source=source,
        )

        formatter = BibTeXFormatter()
        result = formatter.format(citation)

        expected = """
        @book{gunning1952,
          author = {Gunning, R.},
          title = {Technique of clear writing},
          year = {1952},
          publisher = {McGraw-Hill}
        }
        """
        assert result == dedent(expected).strip()

    def test_bibtex_journal_type(self):
        """BibTeX formatter should use @article for journals."""
        source = JournalSource(name="Journal of Applied Psychology")
        citation = Citation(
            authors=["Flesch, R."],
            title="A new readability yardstick",
            year=1948,
            source=source,
        )

        formatter = BibTeXFormatter()
        result = formatter.format(citation)

        expected = """
        @article{flesch1948,
          author = {Flesch, R.},
          title = {A new readability yardstick},
          year = {1948},
          journal = {Journal of Applied Psychology}
        }
        """
        assert result == dedent(expected).strip()

    def test_bibtex_pages_format(self):
        """BibTeX should format pages with double dash."""
        source = JournalSource(pages="221-232")
        citation = Citation(
            authors=["Flesch, R."],
            title="A new readability yardstick",
            year=1948,
            source=source,
        )

        formatter = BibTeXFormatter()
        result = formatter.format(citation)

        # BibTeX uses double dash for page ranges
        assert "221--232" in result or "221-232" in result


class TestFormatterEdgeCases:
    """Test edge cases for all formatters."""

    @pytest.mark.parametrize(
        "formatter_class,expected_contains",
        [
            (
                HarvardFormatter,
                "Kincaid, J.P., Fishburne, R.P., Rogers, R.L., and Chissom, B.S.",
            ),
            (
                APAFormatter,
                "Kincaid, J.P., Fishburne, R.P., Rogers, R.L., & Chissom, B.S.",
            ),
            (
                MLAFormatter,
                "Kincaid, J.P., Fishburne, R.P., Rogers, R.L., and Chissom, B.S.",
            ),
            (
                ChicagoFormatter,
                "Kincaid, J.P., Fishburne, R.P., Rogers, R.L., and Chissom, B.S.",
            ),
            (
                BibTeXFormatter,
                "author = {Kincaid, J.P. and Fishburne, R.P. and Rogers, R.L. and Chissom, B.S.}",
            ),
        ],
    )
    def test_formatter_handles_multiple_authors(
        self, formatter_class, expected_contains
    ):
        """Formatters should handle multiple authors correctly."""
        citation = Citation(
            authors=[
                "Kincaid, J.P.",
                "Fishburne, R.P.",
                "Rogers, R.L.",
                "Chissom, B.S.",
            ],
            title="Derivation of new readability formulas",
            year=1975,
        )

        formatter = formatter_class()
        result = formatter.format(citation)

        assert isinstance(result, str)
        assert expected_contains in result

    @pytest.mark.parametrize(
        "formatter_class",
        [
            HarvardFormatter,
            APAFormatter,
            MLAFormatter,
            ChicagoFormatter,
            BibTeXFormatter,
        ],
    )
    def test_formatter_handles_special_characters(self, formatter_class):
        """Formatters should handle special characters in titles."""
        citation = Citation(
            authors=["Test, A."],
            title="Title with special chars: —",
            year=2020,
        )

        formatter = formatter_class()
        result = formatter.format(citation)

        assert isinstance(result, str)
        assert "—" in result
        # Ensure the special character is preserved in the title
        assert (
            "Title with special chars: —" in result
            or '"Title With Special Chars: —"' in result
        )

    @pytest.mark.parametrize(
        "formatter_class",
        [
            HarvardFormatter,
            APAFormatter,
            MLAFormatter,
            ChicagoFormatter,
        ],
    )
    def test_formatter_handles_unicode(self, formatter_class):
        """Formatters should handle unicode characters."""
        citation = Citation(authors=["Müller, J."], title="Über readability", year=2020)

        formatter = formatter_class()
        result = formatter.format(citation)

        assert isinstance(result, str)
        # Unicode characters should be preserved
        assert "Müller" in result
        assert "Über" in result


@pytest.mark.parametrize("formatter_class", [MLAFormatter, ChicagoFormatter])
@pytest.mark.parametrize(
    "title,language,expected",
    [
        ("OSMAN - a novel metric", None, "OSMAN - A Novel Metric"),
        ("The SMOG of the city", "en", "The SMOG of the City"),
        (
            "Medidas sencillas de lecturabilidad",
            "es",
            "Medidas sencillas de lecturabilidad",
        ),
    ],
)
def test_title_case(formatter_class, title, language, expected):
    citation = Citation(authors=["A"], title=title, year=2000, language=language)

    assert f'"{expected}"' in formatter_class().format(citation)


@pytest.mark.parametrize(
    "formatter_class",
    [HarvardFormatter, APAFormatter, ChicagoFormatter, BibTeXFormatter],
)
def test_web_source_has_url(formatter_class):
    citation = Citation(
        authors=["A"], title="T", year=2000, source=WebSource(url="https://example.com")
    )

    assert "https://example.com" in formatter_class().format(citation)


def test_apa_title_with_question_mark():
    citation = Citation(authors=["A"], title="Is it readable?", year=2000)

    assert APAFormatter().format(citation) == "A. (2000). Is it readable?"
