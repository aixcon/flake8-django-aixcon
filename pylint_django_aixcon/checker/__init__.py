"""Per-rule class-based checkers (DJA001-DJA015, plus W9001)."""

from __future__ import annotations

from .BareRequestParameterCastingChecker import BareRequestParameterCastingChecker
from .DjangoConventionModuleNotAtAppRootChecker import DjangoConventionModuleNotAtAppRootChecker
from .DjangoFilterSetChecker import DjangoFilterSetChecker
from .DjangoFilterSetInParametersChecker import DjangoFilterSetInParametersChecker
from .DjangoPaginationOutsidePaginationModuleChecker import (
    DjangoPaginationOutsidePaginationModuleChecker,
)
from .DjangoSchemaTagNotFromTagsModuleChecker import DjangoSchemaTagNotFromTagsModuleChecker
from .DjangoSchemaTagStringLiteralChecker import DjangoSchemaTagStringLiteralChecker
from .DjangoSensitiveUserIdInUrlChecker import DjangoSensitiveUserIdInUrlChecker
from .DjangoSerializerOutsideSerializersModuleChecker import (
    DjangoSerializerOutsideSerializersModuleChecker,
)
from .DjangoTagConstantOutsideTagsModuleChecker import DjangoTagConstantOutsideTagsModuleChecker
from .DjangoTestOutsideTestsModuleChecker import DjangoTestOutsideTestsModuleChecker
from .DjangoUrlOutsideUrlsModuleChecker import DjangoUrlOutsideUrlsModuleChecker
from .DjangoViewOutsideViewsModuleChecker import DjangoViewOutsideViewsModuleChecker
from .DjangoViewsetActionExtendSchemaChecker import DjangoViewsetActionExtendSchemaChecker
from .view import DjangoResponseChecker, DjangoViewChecker

CHECKERS = [
    BareRequestParameterCastingChecker,
    DjangoFilterSetInParametersChecker,
    DjangoSensitiveUserIdInUrlChecker,
    DjangoPaginationOutsidePaginationModuleChecker,
    DjangoViewOutsideViewsModuleChecker,
    DjangoSerializerOutsideSerializersModuleChecker,
    DjangoUrlOutsideUrlsModuleChecker,
    DjangoConventionModuleNotAtAppRootChecker,
    DjangoTestOutsideTestsModuleChecker,
    DjangoTagConstantOutsideTagsModuleChecker,
    DjangoSchemaTagStringLiteralChecker,
    DjangoSchemaTagNotFromTagsModuleChecker,
    DjangoViewsetActionExtendSchemaChecker,
    DjangoFilterSetChecker,
    DjangoViewChecker,
    DjangoResponseChecker,
]
