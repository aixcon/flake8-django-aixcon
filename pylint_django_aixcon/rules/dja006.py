"""DJA006: serializer classes must live in ``serializers.py`` / a ``serializers/`` package."""

from __future__ import annotations

from astroid import nodes

from .._helpers import attr_or_name, is_in_module_or_package, module_file

MSGID = "C9906"
SYMBOL = "django-serializer-outside-serializers-module"
MESSAGE = (
    "DJA006 custom serializer class should be defined in serializers.py or serializers "
    "packages, not defined here",
    SYMBOL,
    "DRF serializer classes must be defined in a serializers.py module or a "
    "serializers/ package so serializers are easy to locate.",
)

_BASES = frozenset({
    "Serializer",
    "ModelSerializer",
    "HyperlinkedModelSerializer",
    "ListSerializer",
})


def visit_classdef(checker, node: nodes.ClassDef) -> None:
    for base in node.bases:
        if attr_or_name(base) in _BASES:
            if not is_in_module_or_package(module_file(node), "serializers"):
                checker.add_message(SYMBOL, node=node)
            break
