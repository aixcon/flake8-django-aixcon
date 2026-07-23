"""DJA001: bare int()/float()/Decimal cast on a request param ``.get(...)``."""

from __future__ import annotations

from astroid import nodes

from .._helpers import attr_or_name

MSGID = "W9901"
SYMBOL = "django-bare-request-param-cast"
MESSAGE = (
    "DJA001 avoid bare int()/float() cast on request query/data param — "
    "raises ValueError (500) on invalid input; use a serializers.Serializer for validation",
    SYMBOL,
    "Casting a request query/data parameter directly with int()/float()/Decimal() "
    "raises ValueError (HTTP 500) on invalid input. Validate and coerce the value "
    "through a serializers.Serializer instead.",
)

_CAST_FUNCS = frozenset({"int", "float", "Decimal"})
_REQUEST_ATTRS = frozenset({"query_params", "GET", "POST", "data"})


def visit_call(checker, node: nodes.Call) -> None:
    if attr_or_name(node.func) not in _CAST_FUNCS:
        return
    for arg in node.args:
        if _is_request_param_get(arg):
            checker.add_message(SYMBOL, node=node)
            return


def _is_request_param_get(node: nodes.NodeNG) -> bool:
    """True for ``<request-chain>.<query_params|GET|POST|data>.get(...)`` calls."""
    if not isinstance(node, nodes.Call):
        return False
    if not isinstance(node.func, nodes.Attribute) or node.func.attrname != "get":
        return False
    return _is_request_attribute_chain(node.func.expr)


def _is_request_attribute_chain(node: nodes.NodeNG) -> bool:
    if isinstance(node, nodes.Attribute) and node.attrname in _REQUEST_ATTRS:
        return _is_request_base(node.expr)
    return False


def _is_request_base(node: nodes.NodeNG) -> bool:
    """True if node is ``request`` or any attribute chain ending in ``request``."""
    if isinstance(node, nodes.Name):
        return node.name == "request"
    if isinstance(node, nodes.Attribute):
        if node.attrname == "request":
            return True
        return _is_request_base(node.expr)
    return False
