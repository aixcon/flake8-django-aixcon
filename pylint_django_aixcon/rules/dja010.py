"""DJA010: ``APP_<X>_TAG`` constants must live in ``tags.py`` / a ``tags/`` package."""

from __future__ import annotations

import re

from astroid import nodes

from .._helpers import is_in_module_or_package, module_file

MSGID = "C9910"
SYMBOL = "django-tag-constant-outside-tags-module"
MESSAGE = (
    "DJA010 tag constant should be defined in tags.py, not defined here",
    SYMBOL,
    "Tag constants named APP_<X>_TAG must be defined in a tags.py module or a tags/ "
    "package so drf-spectacular tags share a single source of truth.",
)

_TAG_CONSTANT_PATTERN = re.compile(r"^APP_[A-Z0-9]+_TAG$")


def visit_assign(checker, node: nodes.Assign) -> None:
    if len(node.targets) != 1 or not isinstance(node.targets[0], nodes.AssignName):
        return
    if not _TAG_CONSTANT_PATTERN.match(node.targets[0].name):
        return
    if not _is_valid_tag_value(node.value):
        return
    if not is_in_module_or_package(module_file(node), "tags"):
        checker.add_message(SYMBOL, node=node)


def _is_valid_tag_value(node: nodes.NodeNG) -> bool:
    """A tag value is a string literal or a list/tuple of string literals."""
    if isinstance(node, nodes.Const) and isinstance(node.value, str):
        return True
    if isinstance(node, (nodes.List, nodes.Tuple)):
        return all(
            isinstance(elt, nodes.Const) and isinstance(elt.value, str)
            for elt in node.elts
        )
    return False
