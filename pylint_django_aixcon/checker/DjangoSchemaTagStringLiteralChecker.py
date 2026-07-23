"""DJA011: ``@extend_schema(tags=...)`` must reference constants, not string literals."""

from __future__ import annotations

from astroid import nodes
from pylint.lint import PyLinter

from ._base import AixconChecker, attr_or_name

_EXTEND_SCHEMA_NAMES = frozenset({"extend_schema", "extend_schema_view"})


class DjangoSchemaTagStringLiteralChecker(AixconChecker):
    name = "django-schema-tag-string-literal"
    msgs = {
        "C9911": (
            "DJA011 extend_schema tags should reference a constant imported from tags.py, "
            "not a string literal",
            name,
            "@extend_schema(tags=...) / @extend_schema_view(tags=...) should reference tag "
            "constants (e.g. imported from tags.py), not hardcoded string literals.",
        ),
    }

    def __init__(self, linter: PyLinter):
        super().__init__(linter)

    def visit_call(self, node: nodes.Call) -> None:
        if attr_or_name(node.func) not in _EXTEND_SCHEMA_NAMES:
            return
        for keyword in node.keywords:
            if keyword.arg == "tags":
                self._check_tags_value(keyword.value)

    def _check_tags_value(self, node: nodes.NodeNG) -> None:
        """Flag string literals; leave Name/Attribute/Call/Starred references alone."""
        if isinstance(node, (nodes.List, nodes.Tuple)):
            for element in node.elts:
                if isinstance(element, nodes.Const) and isinstance(element.value, str):
                    self.add_message(self.name, node=element)
        elif isinstance(node, nodes.Const) and isinstance(node.value, str):
            self.add_message(self.name, node=node)
