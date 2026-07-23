"""DJA002: FilterSet passed directly to ``parameters=`` in ``@extend_schema``."""

from __future__ import annotations

from astroid import nodes

from .._helpers import attr_or_name

MSGID = "C9902"
SYMBOL = "django-filterset-in-parameters"
MESSAGE = (
    "DJA002 pass FilterSet through filterset_to_parameters() instead of "
    "hardcoding it in parameters=",
    SYMBOL,
    "A FilterSet handed straight to @extend_schema(parameters=[...]) is not expanded "
    "into query parameters; wrap it with filterset_to_parameters().",
)


def visit_call(checker, node: nodes.Call) -> None:
    if attr_or_name(node.func) != "extend_schema":
        return
    for keyword in node.keywords:
        if keyword.arg == "parameters":
            _check_parameters_value(checker, keyword.value)


def _check_parameters_value(checker, node: nodes.NodeNG) -> None:
    if isinstance(node, nodes.List):
        for element in node.elts:
            if _is_bare_filterset(element):
                checker.add_message(SYMBOL, node=element)
    elif _is_bare_filterset(node):
        checker.add_message(SYMBOL, node=node)


def _is_bare_filterset(node: nodes.NodeNG) -> bool:
    """True for a bare ``Filter``/``FilterSet`` class reference (not wrapped in a call)."""
    if not isinstance(node, nodes.Name):
        return False
    return node.name.endswith("Filter") or node.name.endswith("FilterSet")
