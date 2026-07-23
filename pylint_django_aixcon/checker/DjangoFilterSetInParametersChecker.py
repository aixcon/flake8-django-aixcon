"""DJA002: FilterSet passed directly to ``parameters=`` in ``@extend_schema``."""

from __future__ import annotations

from astroid import nodes

from ._base import AixconChecker, attr_or_name


class DjangoFilterSetInParametersChecker(AixconChecker):
    name = "django-filterset-in-parameters"
    msgs = {
        "C9902": (
            "DJA002 pass FilterSet through filterset_to_parameters() instead of "
            "hardcoding it in parameters=",
            name,
            "A FilterSet handed straight to @extend_schema(parameters=[...]) is not expanded "
            "into query parameters; wrap it with filterset_to_parameters().",
        ),
    }

    def visit_call(self, node: nodes.Call) -> None:
        if attr_or_name(node.func) != "extend_schema":
            return
        for keyword in node.keywords:
            if keyword.arg == "parameters":
                self._check_parameters_value(keyword.value)

    def _check_parameters_value(self, node: nodes.NodeNG) -> None:
        if isinstance(node, nodes.List):
            for element in node.elts:
                if self._is_bare_filterset(element):
                    self.add_message(self.name, node=element)
        elif self._is_bare_filterset(node):
            self.add_message(self.name, node=node)

    def _is_bare_filterset(self, node: nodes.NodeNG) -> bool:
        """True for a bare ``Filter``/``FilterSet`` class reference (not wrapped in a call)."""
        if not isinstance(node, nodes.Name):
            return False
        return node.name.endswith("Filter") or node.name.endswith("FilterSet")
