"""DJA009: test-case classes must live in ``tests.py`` / a ``tests/`` package."""

from __future__ import annotations

from astroid import nodes

from ._base import AixconChecker, attr_or_name, is_in_module_or_package, module_file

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


class DjangoTestOutsideTestsModuleChecker(AixconChecker):
    name = "django-test-outside-tests-module"
    msgs = {
        "C9909": (
            "DJA009 custom test class should be defined in tests.py or tests packages, "
            "not defined here",
            name,
            "Django/DRF test-case classes must be defined in a tests.py module or a tests/ "
            "package so the test runner discovers them.",
        ),
    }

    def visit_classdef(self, node: nodes.ClassDef) -> None:
        for base in node.bases:
            if attr_or_name(base) in _BASES:
                if not is_in_module_or_package(module_file(node), "tests"):
                    self.add_message(self.name, node=node)
                break
