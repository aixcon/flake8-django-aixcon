"""DJA006: serializer classes must live in ``serializers.py`` / a ``serializers/`` package."""

from __future__ import annotations

from astroid import nodes

from ._base import AixconChecker, attr_or_name, is_in_module_or_package, module_file

_BASES = frozenset({
    "Serializer",
    "ModelSerializer",
    "HyperlinkedModelSerializer",
    "ListSerializer",
})


class DjangoSerializerOutsideSerializersModuleChecker(AixconChecker):
    name = "django-serializer-outside-serializers-module"
    msgs = {
        "C9906": (
            "DJA006 custom serializer class should be defined in serializers.py or serializers "
            "packages, not defined here",
            name,
            "DRF serializer classes must be defined in a serializers.py module or a "
            "serializers/ package so serializers are easy to locate.",
        ),
    }

    def visit_classdef(self, node: nodes.ClassDef) -> None:
        for base in node.bases:
            if attr_or_name(base) in _BASES:
                if not is_in_module_or_package(module_file(node), "serializers"):
                    self.add_message(self.name, node=node)
                break
