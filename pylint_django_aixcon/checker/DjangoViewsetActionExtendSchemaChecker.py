"""DJA013: ViewSet action methods must not use ``@extend_schema`` directly."""

from __future__ import annotations

from astroid import nodes
from pylint.lint import PyLinter

from ._base import AixconChecker, attr_or_name

_VIEWSET_BASES = frozenset({
    "ViewSet",
    "GenericViewSet",
    "ReadOnlyModelViewSet",
    "ModelViewSet",
})
_STANDARD_ACTIONS = frozenset({
    "list",
    "create",
    "retrieve",
    "update",
    "partial_update",
    "destroy",
})


class DjangoViewsetActionExtendSchemaChecker(AixconChecker):
    name = "django-viewset-action-extend-schema"
    msgs = {
        "C9913": (
            "DJA013 ViewSet action method should not use @extend_schema directly; document "
            "actions via @extend_schema_view at the class level instead",
            name,
            "Document ViewSet actions with @extend_schema_view at the class level instead of "
            "decorating individual action methods (list/create/.../@action) with @extend_schema.",
        ),
    }

    def __init__(self, linter: PyLinter):
        super().__init__(linter)

    def visit_classdef(self, node: nodes.ClassDef) -> None:
        if not any(attr_or_name(base) in _VIEWSET_BASES for base in node.bases):
            return
        for item in node.body:
            if isinstance(item, (nodes.FunctionDef, nodes.AsyncFunctionDef)):
                self._check_action_method(item)

    def _check_action_method(self, node: nodes.FunctionDef) -> None:
        decorators = node.decorators.nodes if node.decorators else []
        is_standard_action = node.name in _STANDARD_ACTIONS
        has_action_decorator = any(self._decorator_name(dec) == "action" for dec in decorators)
        if not (is_standard_action or has_action_decorator):
            return
        for decorator in decorators:
            if self._decorator_name(decorator) == "extend_schema":
                self.add_message(self.name, node=decorator)

    def _decorator_name(self, node: nodes.NodeNG) -> str:
        """Name of a decorator, unwrapping ``@deco(...)`` calls."""
        if isinstance(node, nodes.Call):
            node = node.func
        return attr_or_name(node)
