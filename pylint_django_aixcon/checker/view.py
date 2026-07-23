"""DJA014: ViewSetMixin subclasses must be documented via ``@extend_schema_view``
(or a plain class-level ``@extend_schema``)."""

from __future__ import annotations

from astroid import nodes

from pylint_django_aixcon.checker._base import AixconChecker, attr_or_name

_VIEWSET_BASES = frozenset({
    "ViewSet",
    "GenericViewSet",
    "ReadOnlyModelViewSet",
    "ModelViewSet",
})


class DjangoViewChecker(AixconChecker):
    name = "django-extend-schema-view"
    msgs = {
        "C9914": (
            "DJA014 ViewSetMixin subclass should use @extend_schema_view (or a "
            "class-level @extend_schema) decorator to document its actions, instead of "
            "leaving them undocumented or documenting them inline",
            name,
            "Every ViewSetMixin subclass (ViewSet/GenericViewSet/ModelViewSet/...) should "
            "carry a class-level @extend_schema_view (or plain class-level @extend_schema, "
            "e.g. just to set shared tags=[...]) decorator so its actions are documented "
            "in one place.",
        ),
    }

    def visit_classdef(self, node: nodes.ClassDef) -> None:
        if not self._is_viewset_mixin(node):
            return

        if not self._has_schema_decorator(node):
            self.add_message(self.name, node=node)

    def _is_viewset_mixin(self, node: nodes.ClassDef) -> bool:
        """True if the given class is a subclass of a known DRF ViewSet base."""
        return any(attr_or_name(base) in _VIEWSET_BASES for base in node.bases)

    def _has_schema_decorator(self, node: nodes.ClassDef) -> bool:
        """True if the class carries a class-level @extend_schema_view or @extend_schema."""
        if node.decorators is None:
            return False

        return any(
            isinstance(decorator, nodes.Call)
            and attr_or_name(decorator.func) in ("extend_schema_view", "extend_schema")
            for decorator in node.decorators.nodes
        )
