"""AST visitor implementing DJA007: URL pattern registration location check."""

import ast
import os


class Dja007UrlChecker(ast.NodeVisitor):
    """Check DJA007: URL pattern registrations must be defined in urls.py."""

    def __init__(self, tree: ast.AST, filename: str = ""):
        """Initialize checker with AST tree."""
        self.tree = tree
        self.filename = filename
        self.violations: list[tuple[int, int, str]] = []

    def visit_Call(self, node: ast.Call) -> None:
        """Visit function call nodes to check for URL pattern registrations."""
        func_name = None
        if isinstance(node.func, ast.Name):
            func_name = node.func.id
        elif isinstance(node.func, ast.Attribute):
            func_name = node.func.attr

        if func_name in ("path", "re_path", "include"):
            if not self._is_valid_url_location(self.filename):
                msg = (
                    "DJA007 url pattern registration (path/re_path/include) should "
                    "be defined in urls.py or a urls package, not defined here"
                )
                self.violations.append((node.lineno, node.col_offset, msg))

        self.generic_visit(node)

    def _is_valid_url_location(self, filename: str) -> bool:
        """Check if filename is in a valid URL pattern location.

        Valid locations are:
        - Exact filename urls.py
        - A file inside a urls/ package directory (e.g., myapp/urls/custom.py)
        """
        base_filename = os.path.basename(filename)

        # Check if filename is exactly urls.py
        if base_filename == "urls.py":
            return True

        # Check if the immediate parent directory is exactly "urls"
        parent_dir = os.path.basename(os.path.dirname(filename))
        if parent_dir == "urls":
            return True

        return False
