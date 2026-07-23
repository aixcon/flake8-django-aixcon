"""DJA007: url pattern registrations must live in ``urls.py`` / a ``urls/`` package."""

from __future__ import annotations

from astroid import nodes

from ._base import AixconChecker, attr_or_name, is_in_module_or_package, module_file

_URL_FUNCS = frozenset({"path", "re_path", "include"})


class DjangoUrlOutsideUrlsModuleChecker(AixconChecker):
    name = "django-url-outside-urls-module"
    msgs = {
        "C9907": (
            "DJA007 url pattern registration (path/re_path/include) should be defined in "
            "urls.py or a urls package, not defined here",
            name,
            "path()/re_path()/include() registrations must live in a urls.py module or a "
            "urls/ package so URL configuration stays in one predictable place.",
        ),
    }

    def visit_call(self, node: nodes.Call) -> None:
        if attr_or_name(node.func) in _URL_FUNCS:
            if not is_in_module_or_package(module_file(node), "urls"):
                self.add_message(self.name, node=node)
