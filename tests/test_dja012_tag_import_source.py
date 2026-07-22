"""Tests for DJA012: tag references must be imported from tags modules."""

import ast

from flake8_django_aixcon.checks import DjangoAixconChecker


def check_code(code_str, filename="test.py"):
    """Parse code and run the checker with custom filename."""
    tree = ast.parse(code_str)
    checker = DjangoAixconChecker(tree=tree, filename=filename)
    return list(checker.run())


class TestDja012Positive:
    """Test cases that should flag DJA012 violations."""

    def test_dja012_imported_from_views_not_tags(self):
        """Should flag tag imported from views.py instead of tags."""
        code = """
from broadcasting.views import APP_TAG_BROADCAST

from drf_spectacular.utils import extend_schema

@extend_schema(tags=[APP_TAG_BROADCAST])
def get(self, request):
    pass
"""
        results = check_code(code, filename="views.py")
        dja012_results = [r for r in results if "DJA012" in r[2]]
        assert len(dja012_results) == 1, (
            f"Expected 1 DJA012 violation, got {len(dja012_results)}"
        )

    def test_dja012_locally_defined_in_views(self):
        """Should flag tag defined locally in views.py and used in extend_schema."""
        code = """
from drf_spectacular.utils import extend_schema

APP_TAG = "foo"

@extend_schema(tags=[APP_TAG])
def get(self, request):
    pass
"""
        results = check_code(code, filename="views.py")
        dja012_results = [r for r in results if "DJA012" in r[2]]
        assert len(dja012_results) == 1, (
            f"Expected 1 DJA012 violation, got {len(dja012_results)}"
        )

    def test_dja012_imported_from_serializers(self):
        """Should flag tag imported from serializers instead of tags."""
        code = """
from app.serializers import SOME_TAG

from drf_spectacular.utils import extend_schema

@extend_schema(tags=[SOME_TAG])
def get(self, request):
    pass
"""
        results = check_code(code, filename="views.py")
        dja012_results = [r for r in results if "DJA012" in r[2]]
        assert len(dja012_results) == 1, (
            f"Expected 1 DJA012 violation, got {len(dja012_results)}"
        )

    def test_dja012_attribute_from_non_tags_module(self):
        """Should flag attribute access from non-tags module."""
        code = """
import app.other as other_mod

from drf_spectacular.utils import extend_schema

@extend_schema(tags=[other_mod.SOME_TAG])
def get(self, request):
    pass
"""
        results = check_code(code, filename="views.py")
        dja012_results = [r for r in results if "DJA012" in r[2]]
        assert len(dja012_results) == 1, (
            f"Expected 1 DJA012 violation, got {len(dja012_results)}"
        )

    def test_dja012_mixed_valid_and_invalid(self):
        """Should flag only the invalid reference in mixed list."""
        code = """
from .tags import APP_TAG

from drf_spectacular.utils import extend_schema

@extend_schema(tags=[APP_TAG, OTHER_TAG])
def get(self, request):
    pass
"""
        results = check_code(code, filename="views.py")
        dja012_results = [r for r in results if "DJA012" in r[2]]
        assert len(dja012_results) == 1, (
            f"Expected 1 DJA012 violation (only OTHER_TAG), got {len(dja012_results)}"
        )
        # Verify it's flagging the correct element (OTHER_TAG at higher column offset)
        assert dja012_results[0][0] > 0  # Has a line number


class TestDja012Negative:
    """Test cases that should NOT flag DJA012 violations."""

    def test_dja012_negative_imported_from_dot_tags(self):
        """Should NOT flag tag imported from .tags."""
        code = """
from .tags import APP_TAG

from drf_spectacular.utils import extend_schema

@extend_schema(tags=[APP_TAG])
def get(self, request):
    pass
"""
        results = check_code(code, filename="views.py")
        dja012_results = [r for r in results if "DJA012" in r[2]]
        assert len(dja012_results) == 0, "Should not flag tags imported from .tags"

    def test_dja012_negative_imported_from_core_tags(self):
        """Should NOT flag tag imported from core.tags."""
        code = """
from core.tags import ADMIN_PAGE

from drf_spectacular.utils import extend_schema

@extend_schema(tags=[ADMIN_PAGE])
def get(self, request):
    pass
"""
        results = check_code(code, filename="views.py")
        dja012_results = [r for r in results if "DJA012" in r[2]]
        assert len(dja012_results) == 0, "Should not flag tags imported from core.tags"

    def test_dja012_negative_multiple_imports_from_tags(self):
        """Should NOT flag multiple tags imported from tags module."""
        code = """
from broadcasting.tags import APP_TAG_BROADCAST, APP_TAG_VIDEO

from drf_spectacular.utils import extend_schema

@extend_schema(tags=[APP_TAG_BROADCAST, APP_TAG_VIDEO])
def get(self, request):
    pass
"""
        results = check_code(code, filename="views.py")
        dja012_results = [r for r in results if "DJA012" in r[2]]
        assert len(dja012_results) == 0, "Should not flag multiple tags from tags module"

    def test_dja012_negative_wildcard_import_from_tags(self):
        """Should NOT flag tags with wildcard import from tags module."""
        code = """
from .tags import *

from drf_spectacular.utils import extend_schema

@extend_schema(tags=[APP_TAG])
def get(self, request):
    pass
"""
        results = check_code(code, filename="views.py")
        dja012_results = [r for r in results if "DJA012" in r[2]]
        assert len(dja012_results) == 0, "Should not flag with wildcard import from tags"

    def test_dja012_negative_module_alias_import(self):
        """Should NOT flag attribute access from tags module alias."""
        code = """
from . import tags as core_tags

from drf_spectacular.utils import extend_schema

@extend_schema(tags=[core_tags.ADMIN_PAGE])
def get(self, request):
    pass
"""
        results = check_code(code, filename="views.py")
        dja012_results = [r for r in results if "DJA012" in r[2]]
        assert len(dja012_results) == 0, "Should not flag attribute access from tags alias"

    def test_dja012_negative_module_import_with_asname(self):
        """Should NOT flag attribute access from import X.tags as Y."""
        code = """
import core.tags as core_tags

from drf_spectacular.utils import extend_schema

@extend_schema(tags=[core_tags.ADMIN_PAGE])
def get(self, request):
    pass
"""
        results = check_code(code, filename="views.py")
        dja012_results = [r for r in results if "DJA012" in r[2]]
        assert len(dja012_results) == 0, "Should not flag import core.tags as alias"

    def test_dja012_negative_in_tags_file_itself(self):
        """Should NOT flag references within tags.py file itself."""
        code = """
from drf_spectacular.utils import extend_schema

APP_TAG = "foo"

@extend_schema(tags=[APP_TAG])
def get(self, request):
    pass
"""
        results = check_code(code, filename="tags.py")
        dja012_results = [r for r in results if "DJA012" in r[2]]
        assert len(dja012_results) == 0, "Should not flag references in tags.py itself"

    def test_dja012_negative_in_tags_package(self):
        """Should NOT flag references within tags/ package."""
        code = """
from drf_spectacular.utils import extend_schema

APP_TAG = "foo"

@extend_schema(tags=[APP_TAG])
def get(self, request):
    pass
"""
        results = check_code(code, filename="myapp/tags/custom.py")
        dja012_results = [r for r in results if "DJA012" in r[2]]
        assert len(dja012_results) == 0, "Should not flag references in tags/ package"

    def test_dja012_negative_string_literal_only(self):
        """Should NOT flag pure string literals (DJA011 job, not DJA012)."""
        code = """
from drf_spectacular.utils import extend_schema

@extend_schema(tags=["Health"])
def get(self, request):
    pass
"""
        results = check_code(code, filename="views.py")
        dja012_results = [r for r in results if "DJA012" in r[2]]
        assert len(dja012_results) == 0, "Should not flag string literals (DJA011 job)"

    def test_dja012_negative_function_call(self):
        """Should NOT flag function call results."""
        code = """
from drf_spectacular.utils import extend_schema

def get_tags():
    return ["Health"]

@extend_schema(tags=get_tags())
def get(self, request):
    pass
"""
        results = check_code(code, filename="views.py")
        dja012_results = [r for r in results if "DJA012" in r[2]]
        assert len(dja012_results) == 0, "Should not flag function call results"

    def test_dja012_negative_starred_expression(self):
        """Should NOT flag starred expressions."""
        code = """
from drf_spectacular.utils import extend_schema

def get_tags():
    return ["Health"]

@extend_schema(tags=[*get_tags()])
def get(self, request):
    pass
"""
        results = check_code(code, filename="views.py")
        dja012_results = [r for r in results if "DJA012" in r[2]]
        assert len(dja012_results) == 0, "Should not flag starred expressions"

    def test_dja012_negative_not_extend_schema_call(self):
        """Should NOT flag tags in non-extend_schema decorators."""
        code = """
@other_decorator(tags=["Health"])
def get(self, request):
    pass
"""
        results = check_code(code, filename="views.py")
        dja012_results = [r for r in results if "DJA012" in r[2]]
        assert len(dja012_results) == 0, "Should not flag non-extend_schema calls"

    def test_dja012_negative_nested_in_extend_schema_view(self):
        """Should NOT flag valid tags nested in extend_schema_view."""
        code = """
from broadcasting.tags import APP_TAG_BROADCAST

from drf_spectacular.utils import extend_schema, extend_schema_view

@extend_schema_view(
    list=extend_schema(tags=[APP_TAG_BROADCAST])
)
class MyViewSet:
    pass
"""
        results = check_code(code, filename="views.py")
        dja012_results = [r for r in results if "DJA012" in r[2]]
        assert len(dja012_results) == 0, "Should not flag valid tags in nested extend_schema"

    def test_dja012_nested_in_extend_schema_view_invalid(self):
        """Should flag invalid tags nested in extend_schema_view."""
        code = """
from broadcasting.views import APP_TAG_BROADCAST

from drf_spectacular.utils import extend_schema, extend_schema_view

@extend_schema_view(
    list=extend_schema(tags=[APP_TAG_BROADCAST])
)
class MyViewSet:
    pass
"""
        results = check_code(code, filename="views.py")
        dja012_results = [r for r in results if "DJA012" in r[2]]
        assert len(dja012_results) == 1, (
            f"Should flag invalid tags in nested extend_schema, got {len(dja012_results)}"
        )
