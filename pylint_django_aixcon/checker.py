"""The combined pylint checker for Aixcon Django conventions (DJA001–DJA013).

All rules live in a single :class:`~pylint.checkers.BaseChecker` so their numeric
message ids share one two-digit block (``99`` — the range pylint reserves for plugins)
and DJA012's per-module import state has a stable home. Each rule's logic stays in its
own ``rules/dja0NN.py`` module; this class only wires the AST callbacks together.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from astroid import nodes
from pylint.checkers import BaseChecker

from .rules import (
    dja001,
    dja002,
    dja003,
    dja004,
    dja005,
    dja006,
    dja007,
    dja008,
    dja009,
    dja010,
    dja011,
    dja012,
    dja013,
)

if TYPE_CHECKING:
    from pylint.lint import PyLinter

_RULES = (
    dja001,
    dja002,
    dja003,
    dja004,
    dja005,
    dja006,
    dja007,
    dja008,
    dja009,
    dja010,
    dja011,
    dja012,
    dja013,
)


class DjangoAixconChecker(BaseChecker):
    """Enforce Aixcon Django project conventions (ported from flake8-django-aixcon)."""

    name = "django-aixcon"
    msgs = {rule.MSGID: rule.MESSAGE for rule in _RULES}

    # --- module: run first so DJA012 import state / skip flag is ready for calls ---
    def visit_module(self, node: nodes.Module) -> None:
        dja012.visit_module(self, node)
        dja008.visit_module(self, node)

    # --- call-based rules ---
    def visit_call(self, node: nodes.Call) -> None:
        dja001.visit_call(self, node)
        dja002.visit_call(self, node)
        dja003.visit_call(self, node)
        dja007.visit_call(self, node)
        dja011.visit_call(self, node)
        dja012.visit_call(self, node)

    # --- class-based rules ---
    def visit_classdef(self, node: nodes.ClassDef) -> None:
        dja004.visit_classdef(self, node)
        dja005.visit_classdef(self, node)
        dja006.visit_classdef(self, node)
        dja009.visit_classdef(self, node)
        dja013.visit_classdef(self, node)

    # --- assignment-based rules ---
    def visit_assign(self, node: nodes.Assign) -> None:
        dja010.visit_assign(self, node)


def register(linter: PyLinter) -> None:
    """Register the checker (also usable directly as a plugin entry point)."""
    linter.register_checker(DjangoAixconChecker(linter))
