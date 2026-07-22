"""AST visitor implementing DJA004: pagination class location check."""

import ast
import os


class Dja004PaginationChecker(ast.NodeVisitor):
    """Check DJA004: custom pagination classes must be defined in pagination.py."""

    # Base class names to check for
    PAGINATION_BASES = {
        "PageNumberPagination",
        "LimitOffsetPagination",
        "CursorPagination",
        "BasePagination",
    }

    def __init__(self, tree: ast.AST, filename: str = ""):
        """Initialize checker with AST tree."""
        self.tree = tree
        self.filename = filename
        self.violations: list[tuple[int, int, str]] = []

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        """Visit class definitions to check if they subclass pagination bases."""
        # Check if any base class matches the pagination bases
        for base in node.bases:
            base_name = self._get_base_class_name(base)
            if base_name in self.PAGINATION_BASES:
                # If not in a valid pagination location, flag it
                if not self._is_valid_pagination_location(self.filename):
                    msg = (
                        "DJA004 custom pagination class should be defined in "
                        "pagination.py, not defined here"
                    )
                    self.violations.append((node.lineno, node.col_offset, msg))
                break

        self.generic_visit(node)

    def _is_valid_pagination_location(self, filename: str) -> bool:
        """Check if filename is in a valid pagination location.

        Valid locations are:
        - A file named "pagination.py" (e.g., "pagination.py" or "myapp/pagination.py")
        - A file inside a "pagination" package directory (e.g., "myapp/pagination/custom.py")
        """
        base_filename = os.path.basename(filename)
        if base_filename == "pagination.py":
            return True

        # Check if the immediate parent directory is named "pagination"
        parent_dir = os.path.basename(os.path.dirname(filename))
        if parent_dir == "pagination":
            return True

        return False

    def _get_base_class_name(self, node: ast.expr) -> str:
        """Extract the final class name from a base class node.

        Handles both:
        - ast.Name: 'PageNumberPagination' -> 'PageNumberPagination'
        - ast.Attribute: 'pagination.PageNumberPagination' -> 'PageNumberPagination'
        - ast.Attribute: 'rest_framework.pagination.PageNumberPagination' -> 'PageNumberPagination'
        """
        if isinstance(node, ast.Name):
            return node.id
        if isinstance(node, ast.Attribute):
            return node.attr
        return ""
