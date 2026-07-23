"""DJA004: custom pagination classes must live in ``pagination.py`` / ``pagination/``."""

from __future__ import annotations

from astroid import nodes

from ._base import AixconChecker, attr_or_name, is_in_module_or_package, module_file

_BASES = frozenset({
    "PageNumberPagination",
    "LimitOffsetPagination",
    "CursorPagination",
    "BasePagination",
})


class DjangoPaginationOutsidePaginationModuleChecker(AixconChecker):
    name = "django-pagination-outside-pagination-module"
    msgs = {
        "C9904": (
            "DJA004 custom pagination class should be defined in pagination.py, not defined here",
            name,
            "Custom DRF pagination classes must be defined in a pagination.py module or a "
            "pagination/ package so they are easy to locate.",
        ),
    }

    def visit_classdef(self, node: nodes.ClassDef) -> None:
        for base in node.bases:
            if attr_or_name(base) in _BASES:
                if not is_in_module_or_package(module_file(node), "pagination"):
                    self.add_message(self.name, node=node)
                break
