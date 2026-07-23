"""DJA009: test-case classes must live in ``tests.py`` / a ``tests/`` package."""

from __future__ import annotations

from astroid import nodes

from .._helpers import attr_or_name, is_in_module_or_package, module_file

MSGID = "C9909"
SYMBOL = "django-test-outside-tests-module"
MESSAGE = (
    "DJA009 custom test class should be defined in tests.py or tests packages, not defined here",
    SYMBOL,
    "Django/DRF test-case classes must be defined in a tests.py module or a tests/ "
    "package so the test runner discovers them.",
)

_BASES = frozenset({
    "TestCase",
    "SimpleTestCase",
    "TransactionTestCase",
    "LiveServerTestCase",
    "APITestCase",
    "APISimpleTestCase",
    "APITransactionTestCase",
    "APILiveServerTestCase",
})


def visit_classdef(checker, node: nodes.ClassDef) -> None:
    for base in node.bases:
        if attr_or_name(base) in _BASES:
            if not is_in_module_or_package(module_file(node), "tests"):
                checker.add_message(SYMBOL, node=node)
            break
