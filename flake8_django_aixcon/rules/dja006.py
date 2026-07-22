"""AST visitor implementing DJA006: serializer class location check."""

import ast
import os


class Dja006SerializerChecker(ast.NodeVisitor):
    """Check DJA006: custom serializer classes must be defined in serializers.py."""

    # Base class names to check for
    SERIALIZER_BASES = {
        "Serializer",
        "ModelSerializer",
        "HyperlinkedModelSerializer",
        "ListSerializer",
    }

    def __init__(self, tree: ast.AST, filename: str = ""):
        """Initialize checker with AST tree."""
        self.tree = tree
        self.filename = filename
        self.violations: list[tuple[int, int, str]] = []

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        """Visit class definitions to check if they subclass serializer bases."""
        # Check if any base class matches the serializer bases
        for base in node.bases:
            base_name = self._get_base_class_name(base)
            if base_name in self.SERIALIZER_BASES:
                # If not in a valid serializer location, flag it
                if not self._is_valid_serializer_location(self.filename):
                    msg = (
                        "DJA006 custom serializer class should be defined in "
                        "serializers.py or serializers packages, not defined here"
                    )
                    self.violations.append((node.lineno, node.col_offset, msg))
                break

        self.generic_visit(node)

    def _is_valid_serializer_location(self, filename: str) -> bool:
        """Check if filename is in a valid serializer location.

        Valid locations are:
        - A file named "serializers.py" (e.g., "serializers.py" or "myapp/serializers.py")
        - A file inside a "serializers" package directory (e.g., "myapp/serializers/custom.py")
        """
        base_filename = os.path.basename(filename)
        if base_filename == "serializers.py":
            return True

        # Check if the immediate parent directory is named "serializers"
        parent_dir = os.path.basename(os.path.dirname(filename))
        if parent_dir == "serializers":
            return True

        return False

    def _get_base_class_name(self, node: ast.expr) -> str:
        """Extract the final class name from a base class node.

        Handles both:
        - ast.Name: 'Serializer' -> 'Serializer'
        - ast.Attribute: 'serializers.ModelSerializer' -> 'ModelSerializer'
        - ast.Attribute: 'rest_framework.serializers.ModelSerializer' -> 'ModelSerializer'
        """
        if isinstance(node, ast.Name):
            return node.id
        if isinstance(node, ast.Attribute):
            return node.attr
        return ""
