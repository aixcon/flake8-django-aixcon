"""Tests for DJA004: pagination class location check."""

import ast

from flake8_django_aixcon.checks import DjangoAixconChecker


def check_code(code_str, filename="test.py"):
    """Parse code and run the checker with custom filename."""
    tree = ast.parse(code_str)
    checker = DjangoAixconChecker(tree=tree, filename=filename)
    return list(checker.run())


def test_dja004_pagination_in_wrong_file():
    """Should flag PageNumberPagination class in non-pagination.py file."""
    code = """
from rest_framework.pagination import PageNumberPagination

class MyPagination(PageNumberPagination):
    page_size = 10
"""
    results = check_code(code, filename="views.py")
    dja004_results = [r for r in results if "DJA004" in r[2]]
    assert len(dja004_results) == 1
    line, col, msg, _ = dja004_results[0]
    assert "DJA004" in msg
    assert "pagination.py" in msg


def test_dja004_limit_offset_pagination_in_wrong_file():
    """Should flag LimitOffsetPagination class in non-pagination.py file."""
    code = """
from rest_framework.pagination import LimitOffsetPagination

class MyPagination(LimitOffsetPagination):
    default_limit = 20
"""
    results = check_code(code, filename="serializers.py")
    dja004_results = [r for r in results if "DJA004" in r[2]]
    assert len(dja004_results) == 1
    assert "DJA004" in dja004_results[0][2]


def test_dja004_cursor_pagination_in_wrong_file():
    """Should flag CursorPagination class in non-pagination.py file."""
    code = """
from rest_framework.pagination import CursorPagination

class CustomCursorPagination(CursorPagination):
    page_size = 50
    ordering = "-created_at"
"""
    results = check_code(code, filename="models.py")
    dja004_results = [r for r in results if "DJA004" in r[2]]
    assert len(dja004_results) == 1


def test_dja004_base_pagination_in_wrong_file():
    """Should flag BasePagination class in non-pagination.py file."""
    code = """
from rest_framework.pagination import BasePagination

class MyCustomPagination(BasePagination):
    def paginate_queryset(self, queryset, request, view=None):
        return list(queryset)
"""
    results = check_code(code, filename="utils.py")
    dja004_results = [r for r in results if "DJA004" in r[2]]
    assert len(dja004_results) == 1


def test_dja004_pagination_via_attribute_access():
    """Should flag pagination class when base is accessed via attribute."""
    code = """
from rest_framework import pagination

class MyPagination(pagination.PageNumberPagination):
    page_size = 10
"""
    results = check_code(code, filename="views.py")
    dja004_results = [r for r in results if "DJA004" in r[2]]
    assert len(dja004_results) == 1


def test_dja004_pagination_with_full_path_attribute():
    """Should flag pagination when imported with full module path."""
    code = """
import rest_framework.pagination

class MyPagination(rest_framework.pagination.LimitOffsetPagination):
    default_limit = 20
"""
    results = check_code(code, filename="serializers.py")
    dja004_results = [r for r in results if "DJA004" in r[2]]
    assert len(dja004_results) == 1


def test_dja004_negative_pagination_in_pagination_py():
    """Should NOT flag pagination class when in pagination.py file."""
    code = """
from rest_framework.pagination import PageNumberPagination

class MyPagination(PageNumberPagination):
    page_size = 10
"""
    results = check_code(code, filename="pagination.py")
    dja004_results = [r for r in results if "DJA004" in r[2]]
    assert len(dja004_results) == 0


def test_dja004_negative_non_pagination_class():
    """Should NOT flag non-pagination classes regardless of filename."""
    code = """
class MyView:
    def get(self):
        pass

class MyModel:
    name = "test"
"""
    results = check_code(code, filename="views.py")
    dja004_results = [r for r in results if "DJA004" in r[2]]
    assert len(dja004_results) == 0


def test_dja004_negative_custom_base_class():
    """Should NOT flag class that subclasses non-pagination base."""
    code = """
class MyCustomBase:
    pass

class MyClass(MyCustomBase):
    def method(self):
        pass
"""
    results = check_code(code, filename="views.py")
    dja004_results = [r for r in results if "DJA004" in r[2]]
    assert len(dja004_results) == 0


def test_dja004_multiple_pagination_classes_in_wrong_file():
    """Should flag multiple pagination classes in same file."""
    code = """
from rest_framework.pagination import PageNumberPagination, LimitOffsetPagination

class Pagination1(PageNumberPagination):
    page_size = 10

class Pagination2(LimitOffsetPagination):
    default_limit = 20
"""
    results = check_code(code, filename="views.py")
    dja004_results = [r for r in results if "DJA004" in r[2]]
    assert len(dja004_results) == 2


def test_dja004_negative_pagination_package_custom_file():
    """Should NOT flag pagination class in pagination/custom.py (package location)."""
    code = """
from rest_framework.pagination import PageNumberPagination

class MyPagination(PageNumberPagination):
    page_size = 10
"""
    results = check_code(code, filename="myapp/pagination/custom.py")
    dja004_results = [r for r in results if "DJA004" in r[2]]
    assert len(dja004_results) == 0


def test_dja004_negative_pagination_package_init():
    """Should NOT flag pagination class in pagination/__init__.py (package location)."""
    code = """
from rest_framework.pagination import LimitOffsetPagination

class MyPagination(LimitOffsetPagination):
    default_limit = 20
"""
    results = check_code(code, filename="myapp/pagination/__init__.py")
    dja004_results = [r for r in results if "DJA004" in r[2]]
    assert len(dja004_results) == 0


def test_dja004_negative_nested_pagination_package():
    """Should NOT flag pagination class in deeply nested pagination package."""
    code = """
from rest_framework.pagination import CursorPagination

class MyPagination(CursorPagination):
    page_size = 50
"""
    results = check_code(code, filename="apps/myapp/pagination/base.py")
    dja004_results = [r for r in results if "DJA004" in r[2]]
    assert len(dja004_results) == 0


def test_dja004_pagination_bare_filename():
    """Should NOT flag pagination class in bare pagination.py (no directory path)."""
    code = """
from rest_framework.pagination import PageNumberPagination

class MyPagination(PageNumberPagination):
    page_size = 10
"""
    results = check_code(code, filename="pagination.py")
    dja004_results = [r for r in results if "DJA004" in r[2]]
    assert len(dja004_results) == 0


def test_dja004_paginations_plural_wrong_location():
    """Should flag pagination class in paginations/ (plural) — not the exact package name."""
    code = """
from rest_framework.pagination import PageNumberPagination

class MyPagination(PageNumberPagination):
    page_size = 10
"""
    results = check_code(code, filename="myapp/paginations/custom.py")
    dja004_results = [r for r in results if "DJA004" in r[2]]
    assert len(dja004_results) == 1
    assert "DJA004" in dja004_results[0][2]


def test_dja004_pagination_in_views_still_flagged():
    """Should still flag pagination class in views.py (existing violation case)."""
    code = """
from rest_framework.pagination import PageNumberPagination

class MyPagination(PageNumberPagination):
    page_size = 10
"""
    results = check_code(code, filename="views.py")
    dja004_results = [r for r in results if "DJA004" in r[2]]
    assert len(dja004_results) == 1
    assert "DJA004" in dja004_results[0][2]
