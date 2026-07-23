"""Typed base for class-based Aixcon checkers.

pylint discovers ``visit_*``/``leave_*`` methods at runtime (see
``pylint.utils.ast_walker.ASTWalker.add_checker``); the real
:class:`pylint.checkers.BaseChecker` declares none, so IDEs/type checkers
can't see our overrides. Under ``TYPE_CHECKING`` we expose the hooks we use so
they read as recognized overrides. At runtime ``AixconChecker`` *is*
``BaseChecker`` — no behavior change.
"""

from __future__ import annotations

import os
from typing import TYPE_CHECKING

from astroid import nodes
from astroid.bases import Proxy
from pylint.checkers import BaseChecker
from pylint.lint import PyLinter

if TYPE_CHECKING:

    class AixconChecker(BaseChecker):
        def __init__(self, linter: PyLinter) -> None:
            super().__init__(linter)
            ...
        def visit_call(self, node: nodes.Call) -> None: ...
        def visit_classdef(self, node: nodes.ClassDef) -> None: ...
else:
    AixconChecker = BaseChecker


def module_file(node: nodes.NodeNG) -> str:
    """Return the path of the file the node belongs to (``""`` if unknown)."""
    return node.root().file or ""


def is_in_module_or_package(filename: str, stem: str) -> bool:
    """Whether ``filename`` is ``<stem>.py`` or lives in a ``<stem>/`` package dir.

    Valid locations (with ``stem="pagination"``):
    - ``.../myapp/pagination.py``          (module named ``pagination.py``)
    - ``.../myapp/pagination/custom.py``   (any file directly inside ``pagination/``)
    """
    if os.path.basename(filename) == f"{stem}.py":
        return True
    return os.path.basename(os.path.dirname(filename)) == stem


def attr_or_name(node: nodes.NodeNG | Proxy) -> str:
    """Final identifier of a ``Name``/``Attribute`` node, else ``""``.

    - ``Name`` ``PageNumberPagination``                     -> ``PageNumberPagination``
    - ``Attribute`` ``rest_framework.pagination.Foo``       -> ``Foo``
    """
    if isinstance(node, nodes.Name):
        return node.name
    if isinstance(node, nodes.Attribute):
        return node.attrname
    return ""
