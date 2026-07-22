"""AST visitor implementing DJA011: literal tag check."""

import ast


class Dja011LiteralTagChecker(ast.NodeVisitor):
    """Check DJA011: extend_schema tags should reference constants, not string literals."""

    # Decorator/call names whose tags= keyword should be checked
    EXTEND_SCHEMA_NAMES = {"extend_schema", "extend_schema_view"}

    def __init__(self, tree: ast.AST, filename: str = ""):
        """Initialize checker with AST tree."""
        self.tree = tree
        self.filename = filename
        self.violations: list[tuple[int, int, str]] = []

    def visit_Call(self, node: ast.Call) -> None:
        """Visit function call nodes to check for string literals in @extend_schema tags."""
        if self._is_extend_schema_call(node):
            for keyword in node.keywords:
                if keyword.arg == "tags":
                    self._check_tags_value(keyword.value)

        self.generic_visit(node)

    def _is_extend_schema_call(self, node: ast.Call) -> bool:
        """Check if this is a call to extend_schema/extend_schema_view or similar decorator."""
        if isinstance(node.func, ast.Name) and node.func.id in self.EXTEND_SCHEMA_NAMES:
            return True
        if isinstance(node.func, ast.Attribute) and node.func.attr in self.EXTEND_SCHEMA_NAMES:
            return True
        return False

    def _check_tags_value(self, node: ast.expr) -> None:
        """Check the value of tags= for string literals instead of constant references.

        Valid patterns (no flag):
        - Name nodes: APP_TAG, ADMIN_PAGE
        - Attribute access: tags.ADMIN_PAGE, core_tags.APP_TAG
        - Function calls: get_tags()
        - Starred expressions: *get_tags()

        Invalid patterns (flag):
        - String literals in list: ["Health"], ["A", "B"]
        - Bare string literal: "Health"
        """
        if isinstance(node, (ast.List, ast.Tuple)):
            # Check each element in the list/tuple
            for element in node.elts:
                if isinstance(element, ast.Constant) and isinstance(element.value, str):
                    # This is a string literal - flag it
                    msg = (
                        "DJA011 extend_schema tags should reference a constant "
                        "imported from tags.py, not a string literal"
                    )
                    self.violations.append((element.lineno, element.col_offset, msg))
                # Skip non-string elements: Name, Attribute, Call, Starred, etc.
                # Those are valid patterns
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            # Bare string literal (not in a list) - flag it
            msg = (
                "DJA011 extend_schema tags should reference a constant "
                "imported from tags.py, not a string literal"
            )
            self.violations.append((node.lineno, node.col_offset, msg))
        # Anything else (Name, Attribute, Call, etc.) - not flagged, those are fine
