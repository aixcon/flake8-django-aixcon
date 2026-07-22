"""AST visitor implementing DJA008: view/serializer/url/pagination module app root check."""

import ast
import os


class Dja008AppRootChecker(ast.NodeVisitor):
    """Check DJA008: view/serializer/url/pagination/tags modules must be at Django app root."""

    # Convention-based file/package names that must be at the app root
    CONVENTION_FILES = {
        "views.py", "serializers.py", "urls.py", "pagination.py", "tags.py", "tests.py"
    }
    CONVENTION_PACKAGES = {"views", "serializers", "urls", "pagination", "tags", "tests"}

    def __init__(self, tree: ast.AST, filename: str = ""):
        """Initialize checker with AST tree."""
        self.tree = tree
        self.filename = filename
        self.violations: list[tuple[int, int, str]] = []

    def visit_Module(self, node: ast.Module) -> None:
        """Visit module once per file to check app root location."""
        convention_root = self._get_convention_root(self.filename)

        # If this file isn't one this rule cares about, skip
        if convention_root is None:
            return

        # If the convention_root itself contains apps.py, this IS the app root — valid
        if os.path.isfile(os.path.join(convention_root, "apps.py")):
            return

        # Walk upward from convention_root to find the nearest ancestor with apps.py
        ancestor = os.path.dirname(convention_root)
        found_apps_py_ancestor = False

        while ancestor and ancestor != os.path.dirname(ancestor):  # Stop at root
            if os.path.isfile(os.path.join(ancestor, "apps.py")):
                found_apps_py_ancestor = True
                break
            ancestor = os.path.dirname(ancestor)

        # If we found an ancestor with apps.py, this is a violation
        if found_apps_py_ancestor:
            msg = (
                "DJA008 view/serializer/url/pagination/tags modules must be defined "
                "directly in the Django app root (the directory containing "
                "apps.py), not in a nested subdirectory"
            )
            self.violations.append((1, 0, msg))

    def _get_convention_root(self, filename: str) -> str | None:
        """Determine the 'convention root' directory for this file.

        Returns:
        - If filename is one of {views.py, serializers.py, urls.py, pagination.py}:
          return os.path.dirname(filename) (the file's parent dir, which may be the app root)
        - If the parent dir name is one of {views, serializers, urls, pagination}
          (i.e., the file is inside one of those package directories):
          return os.path.dirname(os.path.dirname(filename)) (the package dir's
          parent, likely the app root)
        - Otherwise: return None (this file isn't one this rule cares about)
        """
        basename = os.path.basename(filename)
        dirname = os.path.dirname(filename)
        parent_dir = os.path.basename(dirname)

        # Case 1: filename is one of the convention files
        if basename in self.CONVENTION_FILES:
            return dirname

        # Case 2: parent directory is one of the convention packages
        if parent_dir in self.CONVENTION_PACKAGES:
            return os.path.dirname(
                dirname
            )  # dirname is the package dir; its parent is convention_root

        return None
