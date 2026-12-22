"""The `textstat` command."""

from __future__ import annotations

import argparse
import importlib
import json
import sys
import warnings
from importlib.metadata import version

from textstat import languages
from textstat.citation import list_formatters
from textstat.core import Text


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="textstat",
        description="Statistics and readability scores of texts.",
    )
    parser.add_argument(
        "files",
        nargs="*",
        metavar="FILE",
        help="text files to analyse. Reads from standard input without any, or with -",
    )
    parser.add_argument(
        "-l",
        "--lang",
        default="en",
        choices=languages,
        help="language of the texts (default: en)",
    )
    parser.add_argument(
        "-f",
        "--formula",
        action="append",
        metavar="NAME",
        help="only calculate this formula. Can be used more than once",
    )
    parser.add_argument("--json", action="store_true", help="print the results as JSON")
    parser.add_argument(
        "--list", action="store_true", help="list the formulas of the language"
    )
    parser.add_argument(
        "--cite",
        nargs="?",
        const="harvard",
        choices=list_formatters(),
        metavar="STYLE",
        help="print the citations of the formulas instead of scores. "
        f"One of: {', '.join(list_formatters())} (default: harvard)",
    )
    parser.add_argument(
        "--version", action="version", version=f"textstat {version('textstat')}"
    )
    return parser


def _load(text_class: type[Text], path: str) -> Text:
    return text_class(sys.stdin.read()) if path == "-" else text_class.load(path)


def _analyse(text: Text, formulas: list[str]) -> dict[str, dict[str, float]]:
    return {
        "statistics": {
            "word_count": text.word_count,
            "sentence_count": text.sentence_count,
            "syllable_count": text.syllables,
            "letter_count": text.letter_count,
            "character_count": text.character_count,
        },
        "formulas": {name: getattr(text, name)() for name in formulas},
    }


def _label(name: str) -> str:
    return name.replace("_", " ").capitalize()


def _print_result(path: str, result: dict[str, dict[str, float]]) -> None:
    print(path)
    for name, count in result["statistics"].items():
        print(f"{_label(name)}: {count:,}")
    print()
    for name, score in result["formulas"].items():
        print(f"{_label(name)}: {score:.2f}")


def _print_citations(text_class: type[Text], formulas: list[str], style: str) -> None:
    # More than one formula can come from the same paper
    citations = dict.fromkeys(
        formula.cite(style)
        for formula in (getattr(text_class, name) for name in formulas)
        if hasattr(formula, "cite")
    )
    print("\n".join(citations))


def run(argv: list[str] | None = None) -> int:
    """Run the command, and return its exit code."""
    parser = _parser()
    args = parser.parse_args(argv)

    text_class = importlib.import_module(f"textstat.{args.lang}").Text
    formulas = args.formula or text_class.formulas()

    if unknown := [name for name in formulas if name not in text_class.formulas()]:
        parser.error(
            f"unknown formula for '{args.lang}': {', '.join(unknown)} "
            f"(choose from {', '.join(text_class.formulas())})"
        )

    if args.list:
        print("\n".join(formulas))
        return 0

    if args.cite:
        _print_citations(text_class, formulas, args.cite)
        return 0

    exit_code = 0
    results = {}

    for path in args.files or ["-"]:
        try:
            text = _load(text_class, path)
        except (OSError, UnicodeDecodeError) as error:
            print(f"textstat: {path}: {error}", file=sys.stderr)
            exit_code = 1
            continue

        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            results[path] = _analyse(text, formulas)

        for message in dict.fromkeys(str(warning.message) for warning in caught):
            print(f"textstat: {path}: warning: {message}", file=sys.stderr)

    if args.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    else:
        for index, (path, result) in enumerate(results.items()):
            if index:
                print()
            _print_result(path, result)

    return exit_code


if __name__ == "__main__":
    sys.exit(run())
