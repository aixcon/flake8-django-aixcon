"""AST visitor implementing DJA009: test class location check."""

import ast
import os


class Dja009TestLocationChecker(ast.NodeVisitor):
    """Check DJA009: custom test classes must be defined in tests.py or tests packages."""

    TEST_CASE_BASES = {
        "TestCase",
        "SimpleTestCase",
        "TransactionTestCase",
        "LiveServerTestCase",
        "APITestCase",
        "APISimpleTestCase",
        "APITransactionTestCase",
        "APILiveServerTestCase",
    }

    def __init__(self, tree: ast.AST, filename: str = ""):
        """Initialize checker with AST tree."""
        self.tree = tree
        self.filename = filename
        self.violations: list[tuple[int, int, str]] = []

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        """Visit class definitions to check if they subclass test case bases."""
        # Check if any base class matches the test case bases
        for base in node.bases:
            base_name = self._get_base_class_name(base)
            if base_name in self.TEST_CASE_BASES:
                # If not in a valid test location, flag it
                if not self._is_valid_test_location(self.filename):
                    msg = (
                        "DJA009 custom test class should be defined in "
                        "tests.py or tests packages, not defined here"
                    )
                    self.violations.append((node.lineno, node.col_offset, msg))
                break

        self.generic_visit(node)

    def _is_valid_test_location(self, filename: str) -> bool:
        """Check if filename is in a valid test location.

        Valid locations are:
        - A file named "tests.py" (e.g., "tests.py" or "myapp/tests.py")
        - A file inside a "tests" package directory (e.g., "myapp/tests/custom.py")
        """
        base_filename = os.path.basename(filename)
        if base_filename == "tests.py":
            return True

        # Check if the immediate parent directory is named "tests"
        parent_dir = os.path.basename(os.path.dirname(filename))
        if parent_dir == "tests":
            return True

        return False

    def _get_base_class_name(self, node: ast.expr) -> str:
        """Extract the final class name from a base class node.

        Handles both:
        - ast.Name: 'TestCase' -> 'TestCase'
        - ast.Attribute: 'django.test.TestCase' -> 'TestCase'
        - ast.Attribute: 'rest_framework.test.APITestCase' -> 'APITestCase'
        """
        if isinstance(node, ast.Name):
            return node.id
        if isinstance(node, ast.Attribute):
            return node.attr
        return ""
