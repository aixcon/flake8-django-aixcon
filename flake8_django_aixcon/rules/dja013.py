"""AST visitor implementing DJA013: extend_schema on action method check."""

import ast


class Dja013ActionSchemaChecker(ast.NodeVisitor):
    """Check DJA013: ViewSet action methods should not use @extend_schema directly."""

    # Base class names to check for (real DRF ViewSet-family classes)
    VIEWSET_BASES = {"ViewSet", "GenericViewSet", "ReadOnlyModelViewSet", "ModelViewSet"}

    # Standard DRF action method names
    STANDARD_ACTIONS = {"list", "create", "retrieve", "update", "partial_update", "destroy"}

    # Decorator names to flag on action methods
    EXTEND_SCHEMA_NAMES = {"extend_schema"}

    def __init__(self, tree: ast.AST, filename: str = ""):
        """Initialize checker with AST tree."""
        self.tree = tree
        self.filename = filename
        self.violations: list[tuple[int, int, str]] = []

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        """Visit class definitions to check if they are known DRF ViewSet subclasses."""
        # Check if any base class is in the known ViewSet bases
        is_viewset = any(self._is_viewset_base(base) for base in node.bases)

        if is_viewset:
            # Check all method definitions in this ViewSet
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    self._check_action_method(item)

        self.generic_visit(node)

    def _is_viewset_base(self, node: ast.expr) -> bool:
        """Check if a base class is one of the known DRF ViewSet classes."""
        base_name = self._get_base_class_name(node)
        return base_name in self.VIEWSET_BASES

    def _get_base_class_name(self, node: ast.expr) -> str:
        """Extract the final class name from a base class node.

        Handles both:
        - ast.Name: 'ModelViewSet' -> 'ModelViewSet'
        - ast.Attribute: 'rest_framework.viewsets.ModelViewSet' -> 'ModelViewSet'
        """
        if isinstance(node, ast.Name):
            return node.id
        if isinstance(node, ast.Attribute):
            return node.attr
        return ""

    def _check_action_method(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
        """Check if this method is an action and has @extend_schema decorator."""
        # Check if method is a standard action or has @action decorator
        is_standard_action = node.name in self.STANDARD_ACTIONS
        has_action_decorator = any(self._is_action_decorator(dec) for dec in node.decorator_list)

        if not (is_standard_action or has_action_decorator):
            return

        # Check for @extend_schema decorator on this action method
        for decorator in node.decorator_list:
            if self._is_extend_schema_decorator(decorator):
                msg = (
                    "DJA013 ViewSet action method should not use @extend_schema directly; "
                    "document actions via @extend_schema_view at the class level instead"
                )
                # Get the line/col from the decorator itself
                self.violations.append((decorator.lineno, decorator.col_offset, msg))

    def _is_action_decorator(self, node: ast.expr) -> bool:
        """Check if this is an @action decorator."""
        dec_name = self._get_decorator_name(node)
        return dec_name == "action"

    def _is_extend_schema_decorator(self, node: ast.expr) -> bool:
        """Check if this is an @extend_schema decorator."""
        dec_name = self._get_decorator_name(node)
        return dec_name in self.EXTEND_SCHEMA_NAMES

    def _get_decorator_name(self, node: ast.expr) -> str:
        """Extract decorator name from a decorator node.

        Handles:
        - ast.Name: @extend_schema -> 'extend_schema'
        - ast.Call: @extend_schema(...) -> 'extend_schema'
        - ast.Attribute: @decorators.action -> 'action'
        - ast.Call with Attribute: @decorators.action(...) -> 'action'
        """
        # Unwrap Call nodes to get the actual function being called
        if isinstance(node, ast.Call):
            node = node.func

        # Now extract the final name
        if isinstance(node, ast.Name):
            return node.id
        if isinstance(node, ast.Attribute):
            return node.attr
        return ""
