"""DJA012: schema tag references must be imported from a tags module.

This rule is stateful: ``visit_module`` collects the tag imports for the current
file (and decides whether the file is itself a tags module) before ``visit_call``
inspects each ``@extend_schema(tags=...)`` reference. Each checker instance maintains
its own state for the current file being linted.
"""

from __future__ import annotations

from astroid import nodes
from pylint.lint import PyLinter

from ._base import AixconChecker, attr_or_name, is_in_module_or_package, module_file

_EXTEND_SCHEMA_NAMES = frozenset({"extend_schema", "extend_schema_view"})


class DjangoSchemaTagNotFromTagsModuleChecker(AixconChecker):
    name = "django-schema-tag-not-from-tags-module"
    msgs = {
        "C9912": (
            "DJA012 tag reference should be imported from a tags module "
            "(e.g. `from .tags import APP_TAG`), not from views.py or elsewhere",
            name,
            "Tag constants used in @extend_schema(tags=...) must be imported from a tags "
            "module (tags.py or an app.tags package), not defined locally or imported from "
            "views.py / serializers.py / elsewhere.",
        ),
    }

    def __init__(self, linter: PyLinter):
        super().__init__(linter)
        self._imported: set[str] = set()
        self._aliases: set[str] = set()
        self._wildcard: bool = False
        self._skip: bool = False

    def visit_module(self, node: nodes.Module) -> None:
        """Collect tag imports and the tags-module exemption flag for this file."""
        self._imported = set()
        self._aliases = set()
        self._wildcard = False

        for stmt in node.body:
            if isinstance(stmt, nodes.ImportFrom):
                # `from ....tags import X, Y` (module path ends in "tags")
                if stmt.modname and stmt.modname.split(".")[-1] == "tags":
                    for name, asname in stmt.names:
                        if name == "*":
                            self._wildcard = True
                        else:
                            self._imported.add(asname or name)
                # `from . import tags` / `from myapp import tags` (module alias)
                for name, asname in stmt.names:
                    if name == "tags":
                        self._aliases.add(asname or name)
            elif isinstance(stmt, nodes.Import):
                # `import core.tags as core_tags`
                for name, asname in stmt.names:
                    if name.split(".")[-1] == "tags" and asname is not None:
                        self._aliases.add(asname)

        # A tags module referencing its own constants is exempt.
        self._skip = is_in_module_or_package(module_file(node), "tags")

    def visit_call(self, node: nodes.Call) -> None:
        if self._skip:
            return
        if attr_or_name(node.func) not in _EXTEND_SCHEMA_NAMES:
            return
        for keyword in node.keywords:
            if keyword.arg == "tags":
                self._check_tags_value(keyword.value)

    def _check_tags_value(self, node: nodes.NodeNG) -> None:
        if isinstance(node, (nodes.List, nodes.Tuple)):
            for element in node.elts:
                self._check_tag_reference(element)
        else:
            self._check_tag_reference(node)

    def _check_tag_reference(self, node: nodes.NodeNG) -> None:
        # String literals are DJA011's concern, not ours.
        if isinstance(node, nodes.Const) and isinstance(node.value, str):
            return

        # Bare name, e.g. `APP_TAG`.
        if isinstance(node, nodes.Name):
            if node.name in self._imported or self._wildcard:
                return
            self.add_message(self.name, node=node)
            return

        # Attribute access off a module alias, e.g. `core_tags.ADMIN_PAGE`.
        if isinstance(node, nodes.Attribute) and isinstance(node.expr, nodes.Name):
            if node.expr.name in self._aliases:
                return
            self.add_message(self.name, node=node)
            return

        # Anything else (Call, Starred, chained Attribute, ...) is left alone.
