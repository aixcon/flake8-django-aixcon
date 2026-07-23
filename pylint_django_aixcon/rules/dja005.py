"""DJA005: APIView/ViewSet classes must live in ``views.py`` / a ``views/`` package."""

from __future__ import annotations

from astroid import nodes

from .._helpers import attr_or_name, is_in_module_or_package, module_file

MSGID = "C9905"
SYMBOL = "django-view-outside-views-module"
MESSAGE = (
    "DJA005 custom view class should be defined in views.py or views packages, not defined here",
    SYMBOL,
    "APIView/ViewSet classes must be defined in a views.py module or a views/ package "
    "so views are easy to locate.",
)

_BASES = frozenset({
    "APIView",
    "GenericAPIView",
    "ViewSet",
    "GenericViewSet",
    "ReadOnlyModelViewSet",
    "ModelViewSet",
})


def visit_classdef(checker, node: nodes.ClassDef) -> None:
    for base in node.bases:
        if attr_or_name(base) in _BASES:
            if not is_in_module_or_package(module_file(node), "views"):
                checker.add_message(SYMBOL, node=node)
            break
