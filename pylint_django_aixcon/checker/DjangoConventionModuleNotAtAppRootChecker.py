"""DJA008: convention modules must sit at the Django app root (dir with ``apps.py``)."""

from __future__ import annotations

import os

from astroid import nodes

from ._base import AixconChecker, module_file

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


class DjangoConventionModuleNotAtAppRootChecker(AixconChecker):
    name = "django-convention-module-not-at-app-root"
    msgs = {
        "C9908": (
            "DJA008 view/serializer/url/pagination/tags modules must be defined directly in "
            "the Django app root (the directory containing apps.py), not in a nested "
            "subdirectory, and must not exist as both a <name>.py module and a <name>/ package "
            "for the same app",
            name,
            "Convention modules (views, serializers, urls, pagination, tags, tests) must be "
            "placed directly in the Django app root — the directory that contains apps.py — "
            "not nested inside a subpackage of the app. A convention module must also not exist "
            "as both a flat file (e.g. views.py) and a package (e.g. views/) for the same app, "
            "since only one of the two forms is ever actually imported.",
        ),
    }

    def visit_module(self, node: nodes.Module) -> None:
        filename = module_file(node)
        if self._has_duplicate_package_form(filename):
            # Report at the top of the module rather than the Module node's line 0.
            self.add_message(self.name, node=node, line=1, col_offset=0)
            return

        convention_root = self._convention_root(filename)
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
                self.add_message(self.name, node=node, line=1, col_offset=0)
                return
            ancestor = os.path.dirname(ancestor)

    def _has_duplicate_package_form(self, filename: str) -> bool:
        """Whether ``filename`` is a flat convention file (e.g. ``views.py``) that also has a
        same-named package (e.g. ``views/``) as a sibling — both forms of the same convention
        module must not coexist. Only the flat file is flagged; the package form wins.
        """
        basename = os.path.basename(filename)
        if basename not in _CONVENTION_FILES:
            return False
        stem = basename[: -len(".py")]
        sibling_pkg = os.path.join(os.path.dirname(filename), stem)
        return os.path.isfile(os.path.join(sibling_pkg, "__init__.py"))

    def _convention_root(self, filename: str) -> str | None:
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
