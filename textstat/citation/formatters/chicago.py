"""Chicago citation style formatter."""

from typing import TYPE_CHECKING

from .base import CitationFormatter

if TYPE_CHECKING:  # pragma: no cover
    from textstat.citation.metadata import Citation


class ChicagoFormatter(CitationFormatter):
    """Chicago Manual of Style (17th edition) citation formatter.

    Format: Author. "Title." Journal Volume, no. Issue (Year): Pages.
    """

    def format(self, citation: "Citation") -> str:
        """Format citation in Chicago style.

        Args:
            citation: Citation metadata to format.

        Returns:
            Formatted Chicago citation string.
        """
        parts = []

        # Author.
        author = self.format_author(citation.authors)
        if not author.endswith("."):
            author += "."
        parts.append(author)

        # "Title."
        title = self.format_title(citation)
        parts.append(f'"{title}"')

        # Source details
        if citation.source:
            from textstat.citation.metadata import BookSource, JournalSource, WebSource

            if isinstance(citation.source, JournalSource):
                journal_part = citation.source.name or ""
                if citation.source.volume:
                    journal_part += f" {citation.source.volume}"
                    if citation.source.issue:
                        journal_part += f", no. {citation.source.issue}"
                if citation.year:
                    journal_part += f" ({citation.year})"
                if citation.source.pages:
                    journal_part += f": {citation.source.pages}"
                if journal_part:
                    parts.append(journal_part + ".")
            elif isinstance(citation.source, BookSource):
                if citation.source.publisher:
                    parts.append(f"{citation.source.publisher}, {citation.year}.")
            elif isinstance(citation.source, WebSource):
                parts.append(f"{citation.year}.")
                if citation.source.url:
                    parts.append(f"{citation.source.url}.")
        else:
            parts.append(f"{citation.year}.")

        return " ".join(parts)

    def format_author(self, authors: list[str]) -> str:
        """Format author name(s) in Chicago style.

        Args:
            authors: List of author names.

        Returns:
            Formatted author string.
        """
        if not authors:
            return ""
        if len(authors) == 1:
            return authors[0]
        if len(authors) == 2:
            return f"{authors[0]}, and {authors[1]}"
        # For 3+ authors, use "Author1, Author2, and Author3"
        return ", ".join(authors[:-1]) + f", and {authors[-1]}"
