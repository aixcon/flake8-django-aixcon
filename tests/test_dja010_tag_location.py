"""Tests for DJA010: tag constant location check."""

import ast

from flake8_django_aixcon.checks import DjangoAixconChecker


def check_code(code_str, filename="test.py"):
    """Parse code and run the checker with custom filename."""
    tree = ast.parse(code_str)
    checker = DjangoAixconChecker(tree=tree, filename=filename)
    return list(checker.run())


def test_dja010_single_tag_constant_in_wrong_file():
    """Should flag APP_TOKEN_TAG constant in non-tags.py file."""
    code = """
APP_TOKEN_TAG = "토큰"
"""
    results = check_code(code, filename="views.py")
    dja010_results = [r for r in results if "DJA010" in r[2]]
    assert len(dja010_results) == 1
    line, col, msg, _ = dja010_results[0]
    assert "DJA010" in msg
    assert "tags.py" in msg


def test_dja010_broadcast_tag_constant_in_views():
    """Should flag APP_BROADCAST_TAG constant in views.py."""
    code = """
APP_BROADCAST_TAG = "방송"
"""
    results = check_code(code, filename="views.py")
    dja010_results = [r for r in results if "DJA010" in r[2]]
    assert len(dja010_results) == 1
    assert "DJA010" in dja010_results[0][2]


def test_dja010_multiple_tag_constants_in_wrong_file():
    """Should flag multiple tag constants in same file."""
    code = """
APP_TOKEN_TAG = "토큰"
APP_BROADCAST_TAG = "방송"
"""
    results = check_code(code, filename="views.py")
    dja010_results = [r for r in results if "DJA010" in r[2]]
    assert len(dja010_results) == 2


def test_dja010_tag_list_in_wrong_file():
    """Should flag APP_VIDEO_TAG assigned to list of strings in views.py."""
    code = """
APP_VIDEO_TAG = ["영상통화", "화상"]
"""
    results = check_code(code, filename="views.py")
    dja010_results = [r for r in results if "DJA010" in r[2]]
    assert len(dja010_results) == 1
    assert "DJA010" in dja010_results[0][2]


def test_dja010_negative_tag_in_tags_py():
    """Should NOT flag tag constant when in tags.py file."""
    code = """
APP_TOKEN_TAG = "토큰"
"""
    results = check_code(code, filename="tags.py")
    dja010_results = [r for r in results if "DJA010" in r[2]]
    assert len(dja010_results) == 0


def test_dja010_negative_tag_in_tags_package():
    """Should NOT flag tag constant in tags/ package."""
    code = """
APP_TOKEN_TAG = "토큰"
"""
    results = check_code(code, filename="myapp/tags/custom.py")
    dja010_results = [r for r in results if "DJA010" in r[2]]
    assert len(dja010_results) == 0


def test_dja010_negative_tag_in_tags_init():
    """Should NOT flag tag constant in tags/__init__.py package location."""
    code = """
APP_TOKEN_TAG = "토큰"
"""
    results = check_code(code, filename="myapp/tags/__init__.py")
    dja010_results = [r for r in results if "DJA010" in r[2]]
    assert len(dja010_results) == 0


def test_dja010_negative_bare_app_tag_no_segment():
    """Should NOT flag APP_TAG (bare, no middle segment) — legacy name pattern."""
    code = """
APP_TAG = "사용자"
"""
    results = check_code(code, filename="views.py")
    dja010_results = [r for r in results if "DJA010" in r[2]]
    assert len(dja010_results) == 0


def test_dja010_negative_external_tag_no_app_prefix():
    """Should NOT flag EXTERNAL_TAG (no APP_ prefix)."""
    code = """
EXTERNAL_TAG = "외부"
"""
    results = check_code(code, filename="views.py")
    dja010_results = [r for r in results if "DJA010" in r[2]]
    assert len(dja010_results) == 0


def test_dja010_negative_admin_page_constant():
    """Should NOT flag ADMIN_PAGE constant (real constant from this codebase)."""
    code = """
ADMIN_PAGE = "관리자 페이지"
"""
    results = check_code(code, filename="views.py")
    dja010_results = [r for r in results if "DJA010" in r[2]]
    assert len(dja010_results) == 0


def test_dja010_negative_page_size_constant():
    """Should NOT flag PAGE_SIZE constant (unrelated numeric constant)."""
    code = """
PAGE_SIZE = 10
"""
    results = check_code(code, filename="views.py")
    dja010_results = [r for r in results if "DJA010" in r[2]]
    assert len(dja010_results) == 0


def test_dja010_negative_tag_list_with_non_strings():
    """Should NOT flag APP_TOKEN_TAG with list of non-strings (value shape doesn't match)."""
    code = """
APP_TOKEN_TAG = [1, 2]
"""
    results = check_code(code, filename="views.py")
    dja010_results = [r for r in results if "DJA010" in r[2]]
    assert len(dja010_results) == 0


def test_dja010_negative_tags_plural_directory_wrong():
    """Should flag tag in tags2/ (plural near-miss, not exact name) — violation."""
    code = """
APP_TOKEN_TAG = "토큰"
"""
    results = check_code(code, filename="myapp/tags2/custom.py")
    dja010_results = [r for r in results if "DJA010" in r[2]]
    assert len(dja010_results) == 1


def test_dja010_negative_non_assignment_class_definition():
    """Should not crash or flag unrelated class definitions."""
    code = """
class MyView:
    def get(self):
        pass
"""
    results = check_code(code, filename="views.py")
    dja010_results = [r for r in results if "DJA010" in r[2]]
    assert len(dja010_results) == 0
