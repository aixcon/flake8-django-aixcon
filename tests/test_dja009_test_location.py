"""Tests for DJA009: test class location check."""

from .utils import lint_code, messages_for


def test_dja009_test_case_in_wrong_file():
    """Should flag TestCase subclass in non-tests.py file."""
    code = """
from django.test import TestCase

class MyTests(TestCase):
    def test_thing(self):
        pass
"""
    results = lint_code(code, filename="views.py")
    assert len(messages_for(results, "DJA009")) == 1


def test_dja009_api_test_case_in_wrong_file():
    """Should flag APITestCase subclass in non-tests.py file."""
    code = """
from rest_framework.test import APITestCase

class MyTests(APITestCase):
    def test_thing(self):
        pass
"""
    results = lint_code(code, filename="views.py")
    assert len(messages_for(results, "DJA009")) == 1


def test_dja009_test_case_via_attribute_access():
    """Should flag test class when base is accessed via attribute."""
    code = """
from django import test

class MyTests(test.TestCase):
    def test_thing(self):
        pass
"""
    results = lint_code(code, filename="views.py")
    assert len(messages_for(results, "DJA009")) == 1


def test_dja009_test_case_with_full_path_attribute():
    """Should flag test class when imported with full module path."""
    code = """
import rest_framework.test

class MyTests(rest_framework.test.APITestCase):
    def test_thing(self):
        pass
"""
    results = lint_code(code, filename="utils.py")
    assert len(messages_for(results, "DJA009")) == 1


def test_dja009_multiple_test_cases_in_wrong_file():
    """Should flag multiple test case classes in same file."""
    code = """
from django.test import TestCase, SimpleTestCase

class MyTests(TestCase):
    def test_thing(self):
        pass

class OtherTests(SimpleTestCase):
    def test_other(self):
        pass
"""
    results = lint_code(code, filename="views.py")
    assert len(messages_for(results, "DJA009")) == 2


def test_dja009_negative_test_case_in_tests_py():
    """Should NOT flag test class when in tests.py file."""
    code = """
from django.test import TestCase

class MyTests(TestCase):
    def test_thing(self):
        pass
"""
    results = lint_code(code, filename="tests.py")
    assert len(messages_for(results, "DJA009")) == 0


def test_dja009_negative_test_case_package_custom_file():
    """Should NOT flag test class in tests/custom.py (package location)."""
    code = """
from django.test import TestCase

class MyTests(TestCase):
    def test_thing(self):
        pass
"""
    results = lint_code(code, filename="myapp/tests/custom.py")
    assert len(messages_for(results, "DJA009")) == 0


def test_dja009_negative_test_case_package_init():
    """Should NOT flag test class in tests/__init__.py (package location)."""
    code = """
from rest_framework.test import APITestCase

class MyTests(APITestCase):
    def test_thing(self):
        pass
"""
    results = lint_code(code, filename="myapp/tests/__init__.py")
    assert len(messages_for(results, "DJA009")) == 0


def test_dja009_negative_non_test_class():
    """Should NOT flag non-test-case classes regardless of filename."""
    code = """
class MyView:
    def get(self):
        pass

class MyModel:
    name = "test"
"""
    results = lint_code(code, filename="views.py")
    assert len(messages_for(results, "DJA009")) == 0


def test_dja009_negative_custom_base_class():
    """Should NOT flag class that subclasses a non-test-case base."""
    code = """
class MyCustomBase:
    pass

class MyClass(MyCustomBase):
    def method(self):
        pass
"""
    results = lint_code(code, filename="views.py")
    assert len(messages_for(results, "DJA009")) == 0


def test_dja009_tests_plural_wrong_location():
    """Should flag test class in mytests.py (doesn't match exactly)."""
    code = """
from django.test import TestCase

class MyTests(TestCase):
    def test_thing(self):
        pass
"""
    results = lint_code(code, filename="myapp/mytests.py")
    assert len(messages_for(results, "DJA009")) == 1


def test_dja009_testz_directory_wrong_location():
    """Should flag test class in testz/ (not exact match)."""
    code = """
from rest_framework.test import APITestCase

class MyTests(APITestCase):
    def test_thing(self):
        pass
"""
    results = lint_code(code, filename="myapp/testz/custom.py")
    assert len(messages_for(results, "DJA009")) == 1
