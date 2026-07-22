"""Tests for DJA011: extend_schema tags should reference constants, not string literals."""

import ast

from flake8_django_aixcon.checks import DjangoAixconChecker


def check_code(code_str):
    """Parse code and run the checker."""
    tree = ast.parse(code_str)
    checker = DjangoAixconChecker(tree=tree, filename="test.py")
    return list(checker.run())


def test_dja011_single_string_literal_in_tags_list():
    """Should flag string literal in tags list."""
    code = """
from drf_spectacular.utils import extend_schema

@extend_schema(tags=["Health"])
def get(self, request):
    pass
"""
    results = check_code(code)
    dja011_results = [r for r in results if "DJA011" in r[2]]
    assert len(dja011_results) == 1, (
        f"Expected 1 DJA011 violation, got {len(dja011_results)}"
    )


def test_dja011_korean_string_literal():
    """Should flag Korean string literal in tags."""
    code = """
from drf_spectacular.utils import extend_schema

@extend_schema(tags=["구버전 - jwt"])
def get(self, request):
    pass
"""
    results = check_code(code)
    dja011_results = [r for r in results if "DJA011" in r[2]]
    assert len(dja011_results) == 1, (
        f"Expected 1 DJA011 violation, got {len(dja011_results)}"
    )


def test_dja011_class_level_decorator_with_literal():
    """Should flag string literal in class-level @extend_schema decorator."""
    code = """
from drf_spectacular.utils import extend_schema

@extend_schema(tags=["설문조사"])
class SurveyViewSet:
    pass
"""
    results = check_code(code)
    dja011_results = [r for r in results if "DJA011" in r[2]]
    assert len(dja011_results) == 1, (
        f"Expected 1 DJA011 violation, got {len(dja011_results)}"
    )


def test_dja011_multiple_string_literals_in_tags():
    """Should flag multiple string literals in tags list."""
    code = """
from drf_spectacular.utils import extend_schema

@extend_schema(tags=["A", "B"])
def get(self, request):
    pass
"""
    results = check_code(code)
    dja011_results = [r for r in results if "DJA011" in r[2]]
    assert len(dja011_results) == 2, (
        f"Expected 2 DJA011 violations, got {len(dja011_results)}"
    )


def test_dja011_mixed_reference_and_literal():
    """Should flag only the literal, not the constant reference."""
    code = """
from drf_spectacular.utils import extend_schema

APP_TAG = "app"

@extend_schema(tags=[APP_TAG, "Extra"])
def get(self, request):
    pass
"""
    results = check_code(code)
    dja011_results = [r for r in results if "DJA011" in r[2]]
    assert len(dja011_results) == 1, (
        f"Expected 1 DJA011 violation (only literal), got {len(dja011_results)}"
    )


def test_dja011_bare_string_literal_not_in_list():
    """Should flag bare string literal (not wrapped in list)."""
    code = """
from drf_spectacular.utils import extend_schema

@extend_schema(tags="Health")
def get(self, request):
    pass
"""
    results = check_code(code)
    dja011_results = [r for r in results if "DJA011" in r[2]]
    assert len(dja011_results) == 1, (
        f"Expected 1 DJA011 violation, got {len(dja011_results)}"
    )


def test_dja011_negative_constant_reference():
    """Should NOT flag constant reference (Name node)."""
    code = """
from drf_spectacular.utils import extend_schema

APP_TAG = "app"

@extend_schema(tags=[APP_TAG])
def get(self, request):
    pass
"""
    results = check_code(code)
    dja011_results = [r for r in results if "DJA011" in r[2]]
    assert len(dja011_results) == 0, "Should not flag constant reference"


def test_dja011_negative_multiple_constant_references():
    """Should NOT flag multiple constant references."""
    code = """
from drf_spectacular.utils import extend_schema

APP_VIDEO_TAG = "video"
ADMIN_PAGE = "admin"

@extend_schema(tags=[APP_VIDEO_TAG, ADMIN_PAGE])
def get(self, request):
    pass
"""
    results = check_code(code)
    dja011_results = [r for r in results if "DJA011" in r[2]]
    assert len(dja011_results) == 0, "Should not flag constant references"


def test_dja011_negative_attribute_access():
    """Should NOT flag attribute access (e.g., tags.ADMIN_PAGE)."""
    code = """
from drf_spectacular.utils import extend_schema
from . import tags as core_tags

@extend_schema(tags=[core_tags.ADMIN_PAGE])
def get(self, request):
    pass
"""
    results = check_code(code)
    dja011_results = [r for r in results if "DJA011" in r[2]]
    assert len(dja011_results) == 0, "Should not flag attribute access"


def test_dja011_negative_different_keyword():
    """Should NOT flag string literal in non-tags keyword argument."""
    code = """
from drf_spectacular.utils import extend_schema

@extend_schema(parameters=["not tags kwarg"])
def get(self, request):
    pass
"""
    results = check_code(code)
    dja011_results = [r for r in results if "DJA011" in r[2]]
    assert len(dja011_results) == 0, "Should not flag non-tags keywords"


def test_dja011_negative_plain_string_outside_extend_schema():
    """Should NOT flag string literal outside @extend_schema."""
    code = """
x = "Health"
"""
    results = check_code(code)
    dja011_results = [r for r in results if "DJA011" in r[2]]
    assert len(dja011_results) == 0, "Should not flag string outside @extend_schema"


def test_dja011_negative_call_to_function():
    """Should NOT flag string in tags when passed as function result."""
    code = """
from drf_spectacular.utils import extend_schema

def get_tags():
    return ["Health"]

@extend_schema(tags=get_tags())
def get(self, request):
    pass
"""
    results = check_code(code)
    dja011_results = [r for r in results if "DJA011" in r[2]]
    assert len(dja011_results) == 0, "Should not flag function call results"


def test_dja011_extend_schema_view_direct_literal():
    """Should flag string literal passed directly to extend_schema_view(tags=...)."""
    code = """
from drf_spectacular.utils import extend_schema_view

@extend_schema_view(tags=["Health"])
class MyViewSet:
    pass
"""
    results = check_code(code)
    dja011_results = [r for r in results if "DJA011" in r[2]]
    assert len(dja011_results) == 1, (
        f"Expected 1 DJA011 violation, got {len(dja011_results)}"
    )


def test_dja011_extend_schema_view_nested_extend_schema_literal():
    """Should flag literal tags inside extend_schema() nested within extend_schema_view()."""
    code = """
from drf_spectacular.utils import extend_schema, extend_schema_view

@extend_schema_view(
    list=extend_schema(tags=["Foo"]),
    create=extend_schema(tags=[APP_TAG]),
)
class MyViewSet:
    pass
"""
    results = check_code(code)
    dja011_results = [r for r in results if "DJA011" in r[2]]
    assert len(dja011_results) == 1, (
        f"Expected 1 DJA011 violation (only the literal in list=), got {len(dja011_results)}"
    )


def test_dja011_negative_starred_expression():
    """Should NOT flag starred expression unpacking."""
    code = """
from drf_spectacular.utils import extend_schema

def get_tags():
    return ["Health"]

@extend_schema(tags=[*get_tags()])
def get(self, request):
    pass
"""
    results = check_code(code)
    dja011_results = [r for r in results if "DJA011" in r[2]]
    assert len(dja011_results) == 0, "Should not flag starred expressions"
