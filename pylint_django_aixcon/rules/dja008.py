"""DJA008: convention modules must sit at the Django app root (dir with ``apps.py``)."""

from __future__ import annotations

import os

from astroid import nodes

from .._helpers import module_file

MSGID = "C9908"
SYMBOL = "django-convention-module-not-at-app-root"
MESSAGE = (
    "DJA008 view/serializer/url/pagination/tags modules must be defined directly in "
    "the Django app root (the directory containing apps.py), not in a nested subdirectory",
    SYMBOL,
    "Convention modules (views, serializers, urls, pagination, tags, tests) must be "
    "placed directly in the Django app root — the directory that contains apps.py — "
    "not nested inside a subpackage of the app.",
)

_CONVENTION_FILES = frozenset({
    "views.py",
    "serializers.py",
    "urls.py",
    "pagination.py",
    "tags.py",
    "tests.py",
})
_CONVENTION_PACKAGES = frozenset({
    "views",
    "serializers",
    "urls",
    "pagination",
    "tags",
    "tests",
})


def visit_module(checker, node: nodes.Module) -> None:
    convention_root = _convention_root(module_file(node))
    if convention_root is None:
        return

    # The convention_root itself being the app root (has apps.py) is valid.
    if os.path.isfile(os.path.join(convention_root, "apps.py")):
        return

    # Walk upward: an ancestor with apps.py means this module is nested too deep.
    ancestor = os.path.dirname(convention_root)
    while ancestor and ancestor != os.path.dirname(ancestor):
        if os.path.isfile(os.path.join(ancestor, "apps.py")):
            # Report at the top of the module rather than the Module node's line 0.
            checker.add_message(SYMBOL, node=node, line=1, col_offset=0)
            return
        ancestor = os.path.dirname(ancestor)


def _convention_root(filename: str) -> str | None:
    """Directory that ought to be the app root for a convention module, else ``None``.

    - ``.../app/views.py``            -> ``.../app``            (file's dir)
    - ``.../app/views/custom.py``     -> ``.../app``            (package's parent)
    - ``.../app/models.py``           -> ``None``               (not a convention module)
    """
    basename = os.path.basename(filename)
    dirname = os.path.dirname(filename)
    parent = os.path.basename(dirname)

    if basename in _CONVENTION_FILES:
        return dirname
    if parent in _CONVENTION_PACKAGES:
        return os.path.dirname(dirname)
    return None
