"""Tests for DJA001: bare int()/float() cast on request param .get(...)."""

from .utils import lint_code, messages_for


def test_dja001_bare_int_on_query_params_get():
    """Should flag bare int() cast on request.query_params.get()."""
    code = """
page = int(request.query_params.get("page", 1))
"""
    assert len(messages_for(lint_code(code), "DJA001")) == 1


def test_dja001_bare_float_on_query_params_get():
    """Should flag bare float() cast on request.query_params.get()."""
    code = """
value = float(request.query_params.get("value"))
"""
    assert len(messages_for(lint_code(code), "DJA001")) == 1


def test_dja001_bare_int_on_get_dict():
    """Should flag bare int() cast on request.GET.get()."""
    code = """
page = int(request.GET.get("page"))
"""
    assert len(messages_for(lint_code(code), "DJA001")) == 1


def test_dja001_bare_int_on_post_dict():
    """Should flag bare int() cast on request.POST.get()."""
    code = """
count = int(request.POST.get("count"))
"""
    assert len(messages_for(lint_code(code), "DJA001")) == 1


def test_dja001_bare_int_on_self_request_query_params():
    """Should flag bare int() on self.request.query_params.get()."""
    code = """
class MyView:
    def get(self):
        page = int(self.request.query_params.get("page"))
"""
    assert len(messages_for(lint_code(code), "DJA001")) == 1


def test_dja001_bare_int_on_request_data():
    """Should flag bare int() on request.data.get()."""
    code = """
count = int(request.data.get("count"))
"""
    assert len(messages_for(lint_code(code), "DJA001")) == 1


def test_dja001_negative_serializer_validated_data():
    """Should NOT flag int() on serializer.validated_data (correct pattern)."""
    code = """
serializer = QuerySerializer(data=request.query_params)
if serializer.is_valid():
    page = int(serializer.validated_data["page"])
"""
    assert len(messages_for(lint_code(code), "DJA001")) == 0


def test_dja001_negative_plain_int_conversion():
    """Should NOT flag bare int() when not on request data."""
    code = """
x = int("123")
y = int(variable)
"""
    assert len(messages_for(lint_code(code), "DJA001")) == 0


def test_dja001_negative_int_on_non_request_dict():
    """Should NOT flag int() on non-request dicts."""
    code = """
my_dict = {"page": "1"}
page = int(my_dict.get("page"))
"""
    assert len(messages_for(lint_code(code), "DJA001")) == 0


def test_dja001_decimal_on_query_params():
    """Should flag Decimal() cast on request.query_params.get()."""
    code = """
from decimal import Decimal
price = Decimal(request.query_params.get("price"))
"""
    assert len(messages_for(lint_code(code), "DJA001")) == 1
