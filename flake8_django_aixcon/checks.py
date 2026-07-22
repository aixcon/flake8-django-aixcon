"""Flake8 plugin entry point for Aixcon Django conventions."""

import ast
from collections.abc import Generator

from flake8_django_aixcon.rules import (
    Dja001BareCastChecker,
    Dja002FilterSetChecker,
    Dja003SensitiveUrlChecker,
    Dja004PaginationChecker,
    Dja005ViewChecker,
    Dja006SerializerChecker,
    Dja007UrlChecker,
    Dja008AppRootChecker,
)


class DjangoAixconChecker(ast.NodeVisitor):
    """Main checker class for Aixcon Django conventions."""

    name = "flake8-django-aixcon"
    version = "0.1.0"

    def __init__(self, tree: ast.AST, filename: str = ""):
        """Initialize checker with AST tree."""
        self.tree = tree
        self.filename = filename
        self.violations: list[tuple[int, int, str, type]] = []

    def run(self) -> Generator[tuple[int, int, str, type], None, None]:
        """Run all checks and yield violations."""
        self.violations = []
        for checker_cls in (
            Dja001BareCastChecker,
            Dja002FilterSetChecker,
            Dja003SensitiveUrlChecker,
            Dja004PaginationChecker,
            Dja005ViewChecker,
            Dja006SerializerChecker,
            Dja007UrlChecker,
            Dja008AppRootChecker,
        ):
            sub = checker_cls(self.tree, self.filename)
            sub.visit(self.tree)
            self.violations.extend(
                (line, col, msg, DjangoAixconChecker)
                for line, col, msg in sub.violations
            )
        return (v for v in self.violations)
