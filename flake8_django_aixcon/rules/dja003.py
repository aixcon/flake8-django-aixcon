"""AST visitor implementing DJA003: sensitive URL check."""

import ast
import re


class Dja003SensitiveUrlChecker(ast.NodeVisitor):
    """Check DJA003: sensitive user action exposes user id in URL instead of using /me/."""

    def __init__(self, tree: ast.AST, filename: str = ""):
        """Initialize checker with AST tree."""
        self.tree = tree
        self.filename = filename
        self.violations: list[tuple[int, int, str]] = []

    def visit_Call(self, node: ast.Call) -> None:
        """Visit function call nodes to check for sensitive URLs."""
        func_name = None
        if isinstance(node.func, ast.Name):
            func_name = node.func.id
        elif isinstance(node.func, ast.Attribute):
            func_name = node.func.attr

        if func_name in ("path", "re_path"):
            if node.args:
                pattern_node = node.args[0]
                if isinstance(pattern_node, ast.Constant) and isinstance(
                    pattern_node.value, str
                ):
                    pattern = pattern_node.value
                    if self._contains_pk_converter(
                        pattern
                    ) and self._contains_sensitive_keyword(pattern):
                        msg = (
                            "DJA003 sensitive user action should use /me/ endpoint "
                            "with request.user instead of exposing user id in the URL"
                        )
                        self.violations.append((node.lineno, node.col_offset, msg))

        self.generic_visit(node)

    def _contains_pk_converter(self, pattern: str) -> bool:
        """Check if URL pattern contains <pk>, <id>, or <user_id> converter."""
        regex = r"<(?:[a-zA-Z_]+:)?(?:pk|user_id|id)>"
        return bool(re.search(regex, pattern))

    def _contains_sensitive_keyword(self, pattern: str) -> bool:
        """Check if URL pattern contains password, email, or profile (case-insensitive)."""
        pattern_lower = pattern.lower()
        return any(
            keyword in pattern_lower for keyword in ("password", "email", "profile")
        )
