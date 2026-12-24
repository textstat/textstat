from __future__ import annotations


def get_lang_root(lang: str) -> str:
    """Get the root of a language. For example, "en_US" and "en-US" return "en".
    If the language is already the root, it is returned as is (e.g. "en").

    Parameters
    ----------
    lang : str
        The language of the text.

    Returns
    -------
    str
        The root of the language.
    """
    return lang.replace("-", "_").split("_", 1)[0]
