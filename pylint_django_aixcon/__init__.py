"""pylint-django-aixcon — Aixcon Django project conventions as a pylint plugin.

Load it with ``pylint --load-plugins=pylint_django_aixcon`` or via ``pyproject.toml``::

    [tool.pylint.main]
    load-plugins = ["pylint_django_aixcon"]
"""

from __future__ import annotations

from typing import TYPE_CHECKING

__version__ = "0.2.0"
__author__ = "Aixcon Dev Team"

from pylint_django_aixcon.checker.BareRequestParameterCastingChecker import (
    BareRequestParameterCastingChecker,
)

if TYPE_CHECKING:
    from pylint.lint import PyLinter


def register(linter: PyLinter) -> None:
    linter.register_checker(BareRequestParameterCastingChecker(linter))
