"""DJA007: url pattern registrations must live in ``urls.py`` / a ``urls/`` package."""

from __future__ import annotations

from astroid import nodes

from .._helpers import attr_or_name, is_in_module_or_package, module_file

MSGID = "C9907"
SYMBOL = "django-url-outside-urls-module"
MESSAGE = (
    "DJA007 url pattern registration (path/re_path/include) should be defined in "
    "urls.py or a urls package, not defined here",
    SYMBOL,
    "path()/re_path()/include() registrations must live in a urls.py module or a "
    "urls/ package so URL configuration stays in one predictable place.",
)

_URL_FUNCS = frozenset({"path", "re_path", "include"})


def visit_call(checker, node: nodes.Call) -> None:
    if attr_or_name(node.func) in _URL_FUNCS:
        if not is_in_module_or_package(module_file(node), "urls"):
            checker.add_message(SYMBOL, node=node)
