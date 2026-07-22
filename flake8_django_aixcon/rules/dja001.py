"""AST visitor implementing DJA001: bare cast check."""

import ast


class Dja001BareCastChecker(ast.NodeVisitor):
    """Check DJA001: bare int()/float()/Decimal cast on request param .get(...)"""

    def __init__(self, tree: ast.AST, filename: str = ""):
        """Initialize checker with AST tree."""
        self.tree = tree
        self.filename = filename
        self.violations: list[tuple[int, int, str]] = []

    def visit_Call(self, node: ast.Call) -> None:
        """Visit function call nodes to check for bare casts."""
        func_name = None
        if isinstance(node.func, ast.Name):
            func_name = node.func.id
        elif isinstance(node.func, ast.Attribute):
            func_name = node.func.attr

        if func_name not in ("int", "float", "Decimal"):
            self.generic_visit(node)
            return

        for arg in node.args:
            if self._is_request_param_get(arg):
                msg = (
                    "DJA001 avoid bare int()/float() cast on request query/data param — "
                    "raises ValueError (500) on invalid input; use a serializers.Serializer "
                    "for validation"
                )
                self.violations.append((node.lineno, node.col_offset, msg))
                return

        self.generic_visit(node)

    def _is_request_param_get(self, node: ast.expr) -> bool:
        """Check if node is a .get() call on request.query_params, request.GET, etc."""
        if not isinstance(node, ast.Call):
            return False

        if not isinstance(node.func, ast.Attribute):
            return False

        if node.func.attr != "get":
            return False

        obj = node.func.value
        return self._is_request_attribute_chain(obj)

    def _is_request_attribute_chain(self, node: ast.expr) -> bool:
        """Check if node resolves to request.query_params, request.GET, request.POST, or request.data."""
        if isinstance(node, ast.Attribute):
            attr_name = node.attr
            if attr_name in ("query_params", "GET", "POST", "data"):
                return self._is_request_base(node.value)
        return False

    def _is_request_base(self, node: ast.expr) -> bool:
        """Check if node is 'request' or 'self.request' or any chain ending in 'request'."""
        if isinstance(node, ast.Name):
            return node.id == "request"
        if isinstance(node, ast.Attribute):
            if node.attr == "request":
                return True
            return self._is_request_base(node.value)
        return False
