from astroid import nodes
from pylint.checkers import BaseChecker

from .._helpers import attr_or_name

_CAST_FUNCS = frozenset({"int", "float", "Decimal"})
_REQUEST_ATTRS = frozenset({"query_params", "GET", "POST", "data"})


class BareRequestParameterCastingChecker(BaseChecker):
    name = "bare-request-parameter-casting"
    msgs = {
        "W9901": (
            "DJA001 avoid bare int()/float() cast on request query/data param — "
            "raises ValueError (500) on invalid input; use a serializers.Serializer for validation",
            {name},
            "Casting a request query/data parameter directly with int()/float()/Decimal() "
            "raises ValueError (HTTP 500) on invalid input. Validate and coerce the value "
            "through a serializers.Serializer instead.",
        ),
    }

    def visit_call(self, node: nodes.Call) -> None:
        if attr_or_name(node.func) not in _CAST_FUNCS:
            return
        for arg in node.args:
            if self._is_request_param_get(arg):
                self.add_message(self.name, node=node)
                return


    def _is_request_param_get(self, node: nodes.NodeNG) -> bool:
        """True for ``<request-chain>.<query_params|GET|POST|data>.get(...)`` calls."""
        if not isinstance(node, nodes.Call):
            return False
        if not isinstance(node.func, nodes.Attribute) or node.func.attrname != "get":
            return False
        return self._is_request_attribute_chain(node.func.expr)


    def _is_request_attribute_chain(self, node: nodes.NodeNG) -> bool:
        if isinstance(node, nodes.Attribute) and node.attrname in _REQUEST_ATTRS:
            return self._is_request_base(node.expr)
        return False


    def _is_request_base(self, node: nodes.NodeNG) -> bool:
        """True if node is ``request`` or any attribute chain ending in ``request``."""
        if isinstance(node, nodes.Name):
            return node.name == "request"
        if isinstance(node, nodes.Attribute):
            if node.attrname == "request":
                return True
            return self._is_request_base(node.expr)
        return False
