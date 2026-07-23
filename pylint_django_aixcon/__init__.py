"""pylint-django-aixcon — Aixcon Django project conventions as a pylint plugin.

Load it with ``pylint --load-plugins=pylint_django_aixcon`` or via ``pyproject.toml``::

    [tool.pylint.main]
    load-plugins = ["pylint_django_aixcon"]
"""

from __future__ import annotations

from typing import TYPE_CHECKING

__version__ = "0.2.0"
__author__ = "Aixcon Dev Team"

from pylint_django_aixcon.checker import (
    BareRequestParameterCastingChecker,
    DjangoConventionModuleNotAtAppRootChecker,
    DjangoFilterSetChecker,
    DjangoFilterSetInParametersChecker,
    DjangoPaginationOutsidePaginationModuleChecker,
    DjangoResponseChecker,
    DjangoSchemaTagNotFromTagsModuleChecker,
    DjangoSchemaTagStringLiteralChecker,
    DjangoSensitiveUserIdInUrlChecker,
    DjangoSerializerOutsideSerializersModuleChecker,
    DjangoTagConstantOutsideTagsModuleChecker,
    DjangoTestOutsideTestsModuleChecker,
    DjangoUrlOutsideUrlsModuleChecker,
    DjangoViewChecker,
    DjangoViewOutsideViewsModuleChecker,
    DjangoViewsetActionExtendSchemaChecker,
)

if TYPE_CHECKING:
    from pylint.lint import PyLinter


def register(linter: PyLinter) -> None:
    linter.register_checker(BareRequestParameterCastingChecker(linter))
    linter.register_checker(DjangoFilterSetInParametersChecker(linter))
    linter.register_checker(DjangoSensitiveUserIdInUrlChecker(linter))
    linter.register_checker(DjangoPaginationOutsidePaginationModuleChecker(linter))
    linter.register_checker(DjangoViewOutsideViewsModuleChecker(linter))
    linter.register_checker(DjangoSerializerOutsideSerializersModuleChecker(linter))
    linter.register_checker(DjangoUrlOutsideUrlsModuleChecker(linter))
    linter.register_checker(DjangoConventionModuleNotAtAppRootChecker(linter))
    linter.register_checker(DjangoTestOutsideTestsModuleChecker(linter))
    linter.register_checker(DjangoTagConstantOutsideTagsModuleChecker(linter))
    linter.register_checker(DjangoSchemaTagStringLiteralChecker(linter))
    linter.register_checker(DjangoSchemaTagNotFromTagsModuleChecker(linter))
    linter.register_checker(DjangoViewsetActionExtendSchemaChecker(linter))
    linter.register_checker(DjangoFilterSetChecker(linter))
    linter.register_checker(DjangoViewChecker(linter))
    linter.register_checker(DjangoResponseChecker(linter))
