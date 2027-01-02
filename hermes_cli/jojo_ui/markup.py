"""Optional Rich escaping for submitted CLI messages, not a markup renderer."""
import os

from rich.markup import escape as _rich_escape


def escape(text: str) -> str:
    if os.getenv("JOJO_NATIVE_MARKUP") == "1":
        from .native import escape_markup

        result = escape_markup(text)
        if result is not None:
            return result
    return _rich_escape(text)
