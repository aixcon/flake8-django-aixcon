"""AST visitor implementing DJA012: tag import source check."""

import ast
import os


class Dja012TagImportChecker(ast.NodeVisitor):
    """Check DJA012: tag references must be imported from tags modules."""

    # Decorator/call names whose tags= keyword should be checked
    EXTEND_SCHEMA_NAMES = {"extend_schema", "extend_schema_view"}

    def __init__(self, tree: ast.AST, filename: str = ""):
        """Initialize checker with AST tree."""
        self.tree = tree
        self.filename = filename
        self.violations: list[tuple[int, int, str]] = []
        # Track imports from tags modules
        self.tags_imported_names: set[str] = set()
        self.tags_wildcard_import: bool = False
        self.tags_module_aliases: set[str] = set()

    def visit_Module(self, node: ast.Module) -> None:
        """Visit module to collect import information before checking calls."""
        # Phase 1: Collect import information from top-level statements only
        self._collect_imports(node.body)

        # Phase 2: Skip if this file IS a tags module
        if self._is_valid_tag_location(self.filename):
            return

        # Continue normal traversal
        self.generic_visit(node)

    def _collect_imports(self, statements: list[ast.stmt]) -> None:
        """Collect import information from module-level statements."""
        for stmt in statements:
            # Handle "from X import Y" statements
            if isinstance(stmt, ast.ImportFrom):
                # Check if importing from a tags module
                if stmt.module is not None and stmt.module.split(".")[-1] == "tags":
                    for alias in stmt.names:
                        if alias.name == "*":
                            self.tags_wildcard_import = True
                        else:
                            # Add the bound name (with asname if present)
                            self.tags_imported_names.add(alias.asname or alias.name)

                # Also check for "from . import tags" or "from myapp import tags"
                # (these have module=None or don't end in "tags", but names contain "tags")
                for alias in stmt.names:
                    if alias.name == "tags":
                        self.tags_module_aliases.add(alias.asname or alias.name)

            # Handle "import X" statements
            elif isinstance(stmt, ast.Import):
                for alias in stmt.names:
                    # Check if this is "import core.tags as core_tags"
                    if alias.name.split(".")[-1] == "tags" and alias.asname is not None:
                        self.tags_module_aliases.add(alias.asname)

    def visit_Call(self, node: ast.Call) -> None:
        """Visit function call nodes to check for tag references in @extend_schema."""
        if self._is_extend_schema_call(node):
            for keyword in node.keywords:
                if keyword.arg == "tags":
                    self._check_tags_value(keyword.value)

        self.generic_visit(node)

    def _is_extend_schema_call(self, node: ast.Call) -> bool:
        """Check if this is a call to extend_schema/extend_schema_view."""
        if isinstance(node.func, ast.Name) and node.func.id in self.EXTEND_SCHEMA_NAMES:
            return True
        if isinstance(node.func, ast.Attribute) and node.func.attr in self.EXTEND_SCHEMA_NAMES:
            return True
        return False

    def _check_tags_value(self, node: ast.expr) -> None:
        """Check the value of tags= for valid import sources."""
        if isinstance(node, (ast.List, ast.Tuple)):
            # Check each element in the list/tuple
            for element in node.elts:
                self._check_tag_reference(element)
        else:
            # Bare value case
            self._check_tag_reference(node)

    def _check_tag_reference(self, node: ast.expr) -> None:
        """Check if a tag reference is validly imported from a tags module."""
        # Skip string literals — DJA011's job, not ours
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            return

        # Handle Name references (e.g., APP_TAG)
        if isinstance(node, ast.Name):
            # Valid if imported from tags or wildcard import
            if node.id in self.tags_imported_names or self.tags_wildcard_import:
                return
            # Invalid: not from tags module
            msg = (
                "DJA012 tag reference should be imported from a tags module "
                "(e.g. `from .tags import APP_TAG`), not from views.py or elsewhere"
            )
            self.violations.append((node.lineno, node.col_offset, msg))
            return

        # Handle Attribute references (e.g., core_tags.ADMIN_PAGE)
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
            # Valid if the base is a tags module alias
            if node.value.id in self.tags_module_aliases:
                return
            # Invalid: attribute base not a tags module alias
            msg = (
                "DJA012 tag reference should be imported from a tags module "
                "(e.g. `from .tags import APP_TAG`), not from views.py or elsewhere"
            )
            self.violations.append((node.lineno, node.col_offset, msg))
            return

        # Anything else (Call, Starred, chained Attribute, etc.) — skip, don't flag
        return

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
