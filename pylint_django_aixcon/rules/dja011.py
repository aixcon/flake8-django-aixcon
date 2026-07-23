"""DJA011: ``@extend_schema(tags=...)`` must reference constants, not string literals."""

from __future__ import annotations

from astroid import nodes

from .._helpers import attr_or_name

MSGID = "C9911"
SYMBOL = "django-schema-tag-string-literal"
MESSAGE = (
    "DJA011 extend_schema tags should reference a constant imported from tags.py, "
    "not a string literal",
    SYMBOL,
    "@extend_schema(tags=...) / @extend_schema_view(tags=...) should reference tag "
    "constants (e.g. imported from tags.py), not hardcoded string literals.",
)

_EXTEND_SCHEMA_NAMES = frozenset({"extend_schema", "extend_schema_view"})


def visit_call(checker, node: nodes.Call) -> None:
    if attr_or_name(node.func) not in _EXTEND_SCHEMA_NAMES:
        return
    for keyword in node.keywords:
        if keyword.arg == "tags":
            _check_tags_value(checker, keyword.value)


def _check_tags_value(checker, node: nodes.NodeNG) -> None:
    """Flag string literals; leave Name/Attribute/Call/Starred references alone."""
    if isinstance(node, (nodes.List, nodes.Tuple)):
        for element in node.elts:
            if isinstance(element, nodes.Const) and isinstance(element.value, str):
                checker.add_message(SYMBOL, node=element)
    elif isinstance(node, nodes.Const) and isinstance(node.value, str):
        checker.add_message(SYMBOL, node=node)
