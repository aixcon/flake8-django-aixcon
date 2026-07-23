"""Test helpers: drive every Aixcon Django checker over a code string.

The suite keeps speaking the team's ``DJA0NN`` vocabulary via :data:`SYMBOL`, even
though pylint identifies each rule by a message *symbol* (and a numeric id in block 99).
"""

from __future__ import annotations

import astroid
from pylint.testutils import UnittestLinter
from pylint.utils import ASTWalker

from pylint_django_aixcon.checker import CHECKERS

# DJA code -> pylint message symbol.
SYMBOL = {
    "DJA001": "django-bare-request-param-cast",
    "DJA002": "django-filterset-in-parameters",
    "DJA003": "django-sensitive-user-id-in-url",
    "DJA004": "django-pagination-outside-pagination-module",
    "DJA005": "django-view-outside-views-module",
    "DJA006": "django-serializer-outside-serializers-module",
    "DJA007": "django-url-outside-urls-module",
    "DJA008": "django-convention-module-not-at-app-root",
    "DJA009": "django-test-outside-tests-module",
    "DJA010": "django-tag-constant-outside-tags-module",
    "DJA011": "django-schema-tag-string-literal",
    "DJA012": "django-schema-tag-not-from-tags-module",
    "DJA013": "django-viewset-action-extend-schema",
    "DJA014": "django-extend-schema-view",
    "DJA015": "django-response-status-documented",
}


def lint_code(code: str, filename: str = "test.py"):
    """Run the checker over ``code`` parsed as if it were saved at ``filename``.

    Returns the captured pylint ``MessageTest`` objects. Each has ``.msg_id`` (the
    message *symbol*), ``.line``, ``.col_offset`` and ``.node``.
    """
    linter = UnittestLinter()
    walker = ASTWalker(linter)
    for checker_cls in CHECKERS:
        walker.add_checker(checker_cls(linter))
    module = astroid.parse(code, path=filename)
    walker.walk(module)
    return list(linter.release_messages())


def messages_for(messages, dja_code: str):
    """Filter captured messages down to one DJA rule, e.g. ``messages_for(res, "DJA004")``."""
    symbol = SYMBOL[dja_code]
    return [m for m in messages if m.msg_id == symbol]
