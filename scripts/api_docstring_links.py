# ------------------------------------------------------------
# Copyright (c) Microsoft Corporation.  All rights reserved.
# ------------------------------------------------------------

"""Render unusable Swagger Markdown references as text in generated API docs."""

from __future__ import annotations

import re
_BROKEN_PATH_LINK = re.compile(r"(?<!!)\[([^\]]{1,250})\]\(((?:/|\.\./)[^()\n]*)\)")
_BARE_REFERENCE = re.compile(r"(?<![!\\])\[([^\[\]\n]+)\](?!\s*(?:\(|:)|\[)")
_FENCED_CODE = re.compile(r"(```[\s\S]*?```|`[^`\n]+`)")
_PUBLIC_TYPE = re.compile(r"[A-Z][A-Za-z0-9_]*\Z")


def normalize_docstring_links(
    value: str, *, normalize_bare_references: bool = False,
) -> str:
    """Keep descriptions and targets while removing links with no docs destination."""
    def normalize_prose(prose: str) -> str:
        prose = _BROKEN_PATH_LINK.sub(
            lambda match: f"{match.group(1)} (`{match.group(2)}`)",
            prose,
        )
        if normalize_bare_references:
            prose = _BARE_REFERENCE.sub(
                lambda match: match.group(0)
                if _PUBLIC_TYPE.fullmatch(match.group(1))
                else f"`{match.group(1)}`",
                prose,
            )
        return prose

    return "".join(
        section if section.startswith("`") else normalize_prose(section)
        for section in _FENCED_CODE.split(value)
    )
