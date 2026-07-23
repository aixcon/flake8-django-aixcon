"""DJA004: custom pagination classes must live in ``pagination.py`` / ``pagination/``."""

from __future__ import annotations

from astroid import nodes

from .._helpers import attr_or_name, is_in_module_or_package, module_file

MSGID = "C9904"
SYMBOL = "django-pagination-outside-pagination-module"
MESSAGE = (
    "DJA004 custom pagination class should be defined in pagination.py, not defined here",
    SYMBOL,
    "Custom DRF pagination classes must be defined in a pagination.py module or a "
    "pagination/ package so they are easy to locate.",
)

_BASES = frozenset({
    "PageNumberPagination",
    "LimitOffsetPagination",
    "CursorPagination",
    "BasePagination",
})


def visit_classdef(checker, node: nodes.ClassDef) -> None:
    for base in node.bases:
        if attr_or_name(base) in _BASES:
            if not is_in_module_or_package(module_file(node), "pagination"):
                checker.add_message(SYMBOL, node=node)
            break
