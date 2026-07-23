"""Shared helpers for the pylint-django-aixcon checkers."""

from __future__ import annotations

import os

from astroid import nodes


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


def attr_or_name(node: nodes.NodeNG) -> str:
    """Final identifier of a ``Name``/``Attribute`` node, else ``""``.

    - ``Name`` ``PageNumberPagination``                     -> ``PageNumberPagination``
    - ``Attribute`` ``rest_framework.pagination.Foo``       -> ``Foo``
    """
    if isinstance(node, nodes.Name):
        return node.name
    if isinstance(node, nodes.Attribute):
        return node.attrname
    return ""
