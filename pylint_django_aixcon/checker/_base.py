"""Typed base for class-based Aixcon checkers.

pylint discovers ``visit_*``/``leave_*`` methods at runtime (see
``pylint.utils.ast_walker.ASTWalker.add_checker``); the real
:class:`pylint.checkers.BaseChecker` declares none, so IDEs/type checkers
can't see our overrides. Under ``TYPE_CHECKING`` we expose the hooks we use so
they read as recognized overrides. At runtime ``AixconChecker`` *is*
``BaseChecker`` — no behavior change.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from pylint.checkers import BaseChecker

if TYPE_CHECKING:
    from astroid import nodes

    class AixconChecker(BaseChecker):
        def visit_call(self, node: nodes.Call) -> None: ...
else:
    AixconChecker = BaseChecker
