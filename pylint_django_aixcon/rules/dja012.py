"""DJA012: schema tag references must be imported from a tags module.

This rule is stateful: :func:`visit_module` collects the tag imports for the current
file (and decides whether the file is itself a tags module) before :func:`visit_call`
inspects each ``@extend_schema(tags=...)`` reference. ``DjangoAixconChecker`` guarantees
``visit_module`` runs first for every file.
"""

from __future__ import annotations

from astroid import nodes

from .._helpers import attr_or_name, is_in_module_or_package, module_file

MSGID = "C9912"
SYMBOL = "django-schema-tag-not-from-tags-module"
MESSAGE = (
    "DJA012 tag reference should be imported from a tags module "
    "(e.g. `from .tags import APP_TAG`), not from views.py or elsewhere",
    SYMBOL,
    "Tag constants used in @extend_schema(tags=...) must be imported from a tags "
    "module (tags.py or an app.tags package), not defined locally or imported from "
    "views.py / serializers.py / elsewhere.",
)

_EXTEND_SCHEMA_NAMES = frozenset({"extend_schema", "extend_schema_view"})


def visit_module(checker, node: nodes.Module) -> None:
    """Collect tag imports and the tags-module exemption flag for this file."""
    imported: set[str] = set()
    aliases: set[str] = set()
    wildcard = False

    for stmt in node.body:
        if isinstance(stmt, nodes.ImportFrom):
            # `from ....tags import X, Y` (module path ends in "tags")
            if stmt.modname and stmt.modname.split(".")[-1] == "tags":
                for name, asname in stmt.names:
                    if name == "*":
                        wildcard = True
                    else:
                        imported.add(asname or name)
            # `from . import tags` / `from myapp import tags` (module alias)
            for name, asname in stmt.names:
                if name == "tags":
                    aliases.add(asname or name)
        elif isinstance(stmt, nodes.Import):
            # `import core.tags as core_tags`
            for name, asname in stmt.names:
                if name.split(".")[-1] == "tags" and asname is not None:
                    aliases.add(asname)

    checker._dja012_imported = imported
    checker._dja012_aliases = aliases
    checker._dja012_wildcard = wildcard
    # A tags module referencing its own constants is exempt.
    checker._dja012_skip = is_in_module_or_package(module_file(node), "tags")


def visit_call(checker, node: nodes.Call) -> None:
    if getattr(checker, "_dja012_skip", False):
        return
    if attr_or_name(node.func) not in _EXTEND_SCHEMA_NAMES:
        return
    for keyword in node.keywords:
        if keyword.arg == "tags":
            _check_tags_value(checker, keyword.value)


def _check_tags_value(checker, node: nodes.NodeNG) -> None:
    if isinstance(node, (nodes.List, nodes.Tuple)):
        for element in node.elts:
            _check_tag_reference(checker, element)
    else:
        _check_tag_reference(checker, node)


def _check_tag_reference(checker, node: nodes.NodeNG) -> None:
    # String literals are DJA011's concern, not ours.
    if isinstance(node, nodes.Const) and isinstance(node.value, str):
        return

    # Bare name, e.g. `APP_TAG`.
    if isinstance(node, nodes.Name):
        if node.name in checker._dja012_imported or checker._dja012_wildcard:
            return
        checker.add_message(SYMBOL, node=node)
        return

    # Attribute access off a module alias, e.g. `core_tags.ADMIN_PAGE`.
    if isinstance(node, nodes.Attribute) and isinstance(node.expr, nodes.Name):
        if node.expr.name in checker._dja012_aliases:
            return
        checker.add_message(SYMBOL, node=node)
        return

    # Anything else (Call, Starred, chained Attribute, ...) is left alone.
