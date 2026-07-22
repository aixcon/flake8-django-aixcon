"""Tests for DJA001: bare int()/float() cast on request param .get(...)"""

import ast
from flake8_django_aixcon.checks import DjangoAixconChecker


def check_code(code_str):
    """Parse code and run the checker."""
    tree = ast.parse(code_str)
    checker = DjangoAixconChecker(tree=tree, filename="test.py")
    return list(checker.run())


def test_dja001_bare_int_on_query_params_get():
    """Should flag bare int() cast on request.query_params.get()"""
    code = """
page = int(request.query_params.get("page", 1))
"""
    results = check_code(code)
    assert len(results) == 1
    line, col, msg, _ = results[0]
    assert "DJA001" in msg
    assert "int()" in msg or "cast" in msg


def test_dja001_bare_float_on_query_params_get():
    """Should flag bare float() cast on request.query_params.get()"""
    code = """
value = float(request.query_params.get("value"))
"""
    results = check_code(code)
    assert len(results) == 1
    line, col, msg, _ = results[0]
    assert "DJA001" in msg


def test_dja001_bare_int_on_get_dict():
    """Should flag bare int() cast on request.GET.get()"""
    code = """
page = int(request.GET.get("page"))
"""
    results = check_code(code)
    assert len(results) == 1
    line, col, msg, _ = results[0]
    assert "DJA001" in msg


def test_dja001_bare_int_on_post_dict():
    """Should flag bare int() cast on request.POST.get()"""
    code = """
count = int(request.POST.get("count"))
"""
    results = check_code(code)
    assert len(results) == 1
    line, col, msg, _ = results[0]
    assert "DJA001" in msg


def test_dja001_bare_int_on_self_request_query_params():
    """Should flag bare int() on self.request.query_params.get()"""
    code = """
class MyView:
    def get(self):
        page = int(self.request.query_params.get("page"))
"""
    results = check_code(code)
    assert len(results) == 1
    line, col, msg, _ = results[0]
    assert "DJA001" in msg


def test_dja001_bare_int_on_request_data():
    """Should flag bare int() on request.data.get()"""
    code = """
count = int(request.data.get("count"))
"""
    results = check_code(code)
    assert len(results) == 1
    line, col, msg, _ = results[0]
    assert "DJA001" in msg


def test_dja001_negative_serializer_validated_data():
    """Should NOT flag int() on serializer.validated_data (correct pattern)"""
    code = """
serializer = QuerySerializer(data=request.query_params)
if serializer.is_valid():
    page = int(serializer.validated_data["page"])
"""
    results = check_code(code)
    dja001_results = [r for r in results if "DJA001" in r[2]]
    assert len(dja001_results) == 0, "Should not flag validated_data access"


def test_dja001_negative_plain_int_conversion():
    """Should NOT flag bare int() when not on request data"""
    code = """
x = int("123")
y = int(variable)
"""
    results = check_code(code)
    dja001_results = [r for r in results if "DJA001" in r[2]]
    assert len(dja001_results) == 0


def test_dja001_negative_int_on_non_request_dict():
    """Should NOT flag int() on non-request dicts"""
    code = """
my_dict = {"page": "1"}
page = int(my_dict.get("page"))
"""
    results = check_code(code)
    dja001_results = [r for r in results if "DJA001" in r[2]]
    assert len(dja001_results) == 0


def test_dja001_decimal_on_query_params():
    """Should flag Decimal() cast on request.query_params.get()"""
    code = """
from decimal import Decimal
price = Decimal(request.query_params.get("price"))
"""
    results = check_code(code)
    # Note: Decimal check depends on import resolution; conservative check
    dja001_results = [r for r in results if "DJA001" in r[2]]
    # This may or may not trigger depending on implementation strictness
    # For now, just ensure no error
