"""AST visitor implementing DJA010: tag constant location check."""

import ast
import os
import re


class Dja010TagChecker(ast.NodeVisitor):
    """Check DJA010: tag constants must be defined in tags.py or tags/ package."""

    # Regex to match APP_<X>_TAG pattern (e.g., APP_TOKEN_TAG, APP_BROADCAST_TAG)
    TAG_CONSTANT_PATTERN = re.compile(r"^APP_[A-Z0-9]+_TAG$")

    def __init__(self, tree: ast.AST, filename: str = ""):
        """Initialize checker with AST tree."""
        self.tree = tree
        self.filename = filename
        self.violations: list[tuple[int, int, str]] = []

    def visit_Assign(self, node: ast.Assign) -> None:
        """Visit assignments to check if they are tag constants in wrong location."""
        # Only consider simple assignments: exactly one target, and that target is ast.Name
        if len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            target_name = node.targets[0].id

            # Check if the target name matches the APP_*_TAG pattern
            if self.TAG_CONSTANT_PATTERN.match(target_name):
                # Check if the assigned value is a valid tag value shape
                if self._is_valid_tag_value(node.value):
                    # Check if the location is valid
                    if not self._is_valid_tag_location(self.filename):
                        msg = (
                            "DJA010 tag constant should be defined in tags.py, "
                            "not defined here"
                        )
                        self.violations.append((node.lineno, node.col_offset, msg))

        self.generic_visit(node)

    def _is_valid_tag_value(self, node: ast.expr) -> bool:
        """Check if the value is a valid tag constant value.

        Valid values are:
        - A string literal (ast.Constant with isinstance(value, str))
        - A list/tuple where every element is a string literal
        """
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            return True

        if isinstance(node, (ast.List, ast.Tuple)):
            # All elements must be string constants
            return all(
                isinstance(elt, ast.Constant) and isinstance(elt.value, str)
                for elt in node.elts
            )

        return False

    def _is_valid_tag_location(self, filename: str) -> bool:
        """Check if filename is in a valid tag constant location.

        Valid locations are:
        - A file named "tags.py" (e.g., "tags.py" or "myapp/tags.py")
        - A file inside a "tags" package directory (e.g., "myapp/tags/custom.py")
        """
        base_filename = os.path.basename(filename)
        if base_filename == "tags.py":
            return True

        # Check if the immediate parent directory is named "tags"
        parent_dir = os.path.basename(os.path.dirname(filename))
        if parent_dir == "tags":
            return True

        return False
