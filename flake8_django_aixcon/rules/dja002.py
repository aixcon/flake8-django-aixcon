"""AST visitor implementing DJA002: FilterSet check."""

import ast


class Dja002FilterSetChecker(ast.NodeVisitor):
    """Check DJA002: FilterSet passed directly to parameters= in @extend_schema."""

    def __init__(self, tree: ast.AST, filename: str = ""):
        """Initialize checker with AST tree."""
        self.tree = tree
        self.filename = filename
        self.violations: list[tuple[int, int, str]] = []

    def visit_Call(self, node: ast.Call) -> None:
        """Visit function call nodes to check for FilterSet in @extend_schema."""
        if self._is_extend_schema_call(node):
            for keyword in node.keywords:
                if keyword.arg == "parameters":
                    self._check_parameters_value(keyword.value)

        self.generic_visit(node)

    def _is_extend_schema_call(self, node: ast.Call) -> bool:
        """Check if this is a call to extend_schema or similar decorator."""
        if isinstance(node.func, ast.Name) and node.func.id == "extend_schema":
            return True
        if isinstance(node.func, ast.Attribute) and node.func.attr == "extend_schema":
            return True
        return False

    def _check_parameters_value(self, node: ast.expr) -> None:
        """Check the value of parameters= for bare FilterSet classes."""
        if isinstance(node, ast.List):
            for element in node.elts:
                if self._is_bare_filterset(element):
                    msg = (
                        "DJA002 pass FilterSet through filterset_to_parameters() instead of "
                        "hardcoding it in parameters="
                    )
                    self.violations.append((element.lineno, element.col_offset, msg))
        elif self._is_bare_filterset(node):
            msg = (
                "DJA002 pass FilterSet through filterset_to_parameters() instead of "
                "hardcoding it in parameters="
            )
            self.violations.append((node.lineno, node.col_offset, msg))

    def _is_bare_filterset(self, node: ast.expr) -> bool:
        """Check if node is a bare FilterSet or Filter class reference (not wrapped in a call)."""
        if not isinstance(node, ast.Name):
            return False

        name = node.id
        return name.endswith("Filter") or name.endswith("FilterSet")
