"""DJA005: APIView/ViewSet classes must live in ``views.py`` / a ``views/`` package."""

from __future__ import annotations

from astroid import nodes

from ._base import AixconChecker, attr_or_name, is_in_module_or_package, module_file

_BASES = frozenset({
    "APIView",
    "GenericAPIView",
    "ViewSet",
    "GenericViewSet",
    "ReadOnlyModelViewSet",
    "ModelViewSet",
})


class DjangoViewOutsideViewsModuleChecker(AixconChecker):
    name = "django-view-outside-views-module"
    msgs = {
        "C9905": (
            "DJA005 custom view class should be defined in views.py or views packages, "
            "not defined here",
            name,
            "APIView/ViewSet classes must be defined in a views.py module or a views/ package "
            "so views are easy to locate.",
        ),
    }

    def visit_classdef(self, node: nodes.ClassDef) -> None:
        for base in node.bases:
            if attr_or_name(base) in _BASES:
                if not is_in_module_or_package(module_file(node), "views"):
                    self.add_message(self.name, node=node)
                break
