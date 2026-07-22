"""AST visitor implementing DJA005: view class location check."""

import ast
import os


class Dja005ViewChecker(ast.NodeVisitor):
    """Check DJA005: APIView, ViewSet classes must be defined in views.py or views packages."""

    # Base class names to check for
    VIEW_BASES = {
        "APIView",
        "GenericAPIView",
        "ViewSet",
        "GenericViewSet",
        "ReadOnlyModelViewSet",
        "ModelViewSet",
    }

    def __init__(self, tree: ast.AST, filename: str = ""):
        """Initialize checker with AST tree."""
        self.tree = tree
        self.filename = filename
        self.violations: list[tuple[int, int, str]] = []

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        """Visit class definitions to check if they subclass view bases."""
        # Check if any base class matches the view bases
        for base in node.bases:
            base_name = self._get_base_class_name(base)
            if base_name in self.VIEW_BASES:
                # If not in a valid view location, flag it
                if not self._is_valid_view_location(self.filename):
                    msg = (
                        "DJA005 custom view class should be defined in views.py "
                        "or views packages, not defined here"
                    )
                    self.violations.append((node.lineno, node.col_offset, msg))
                break

        self.generic_visit(node)

    def _is_valid_view_location(self, filename: str) -> bool:
        """Check if filename is in a valid view location.

        Valid locations are:
        - A file named "views.py" (e.g., "views.py" or "myapp/views.py")
        - A file inside a "views" package directory (e.g., "myapp/views/custom.py")
        """
        base_filename = os.path.basename(filename)
        if base_filename == "views.py":
            return True

        # Check if the immediate parent directory is named "views"
        parent_dir = os.path.basename(os.path.dirname(filename))
        if parent_dir == "views":
            return True

        return False

    def _get_base_class_name(self, node: ast.expr) -> str:
        """Extract the final class name from a base class node.

        Handles both:
        - ast.Name: 'APIView' -> 'APIView'
        - ast.Attribute: 'rest_framework.views.APIView' -> 'APIView'
        - ast.Attribute: 'rest_framework.viewsets.ModelViewSet' -> 'ModelViewSet'
        """
        if isinstance(node, ast.Name):
            return node.id
        if isinstance(node, ast.Attribute):
            return node.attr
        return ""
