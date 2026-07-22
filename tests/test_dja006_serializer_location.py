"""Tests for DJA006: serializer class location check."""

import ast

from flake8_django_aixcon.checks import DjangoAixconChecker


def check_code(code_str, filename="test.py"):
    """Parse code and run the checker with custom filename."""
    tree = ast.parse(code_str)
    checker = DjangoAixconChecker(tree=tree, filename=filename)
    return list(checker.run())


def test_dja006_serializer_in_wrong_file():
    """Should flag Serializer class in non-serializers.py file."""
    code = """
from rest_framework.serializers import Serializer

class MySerializer(Serializer):
    name = CharField()
"""
    results = check_code(code, filename="views.py")
    dja006_results = [r for r in results if "DJA006" in r[2]]
    assert len(dja006_results) == 1
    line, col, msg, _ = dja006_results[0]
    assert "DJA006" in msg
    assert "serializers.py" in msg


def test_dja006_model_serializer_in_wrong_file():
    """Should flag ModelSerializer class in non-serializers.py file."""
    code = """
from rest_framework.serializers import ModelSerializer

class UserSerializer(ModelSerializer):
    class Meta:
        model = User
        fields = '__all__'
"""
    results = check_code(code, filename="views.py")
    dja006_results = [r for r in results if "DJA006" in r[2]]
    assert len(dja006_results) == 1
    assert "DJA006" in dja006_results[0][2]


def test_dja006_hyperlinked_model_serializer_in_wrong_file():
    """Should flag HyperlinkedModelSerializer class in non-serializers.py file."""
    code = """
from rest_framework.serializers import HyperlinkedModelSerializer

class UserSerializer(HyperlinkedModelSerializer):
    class Meta:
        model = User
        fields = '__all__'
"""
    results = check_code(code, filename="models.py")
    dja006_results = [r for r in results if "DJA006" in r[2]]
    assert len(dja006_results) == 1


def test_dja006_list_serializer_in_wrong_file():
    """Should flag ListSerializer class in non-serializers.py file."""
    code = """
from rest_framework.serializers import ListSerializer

class MyListSerializer(ListSerializer):
    def to_representation(self, data):
        return super().to_representation(data)
"""
    results = check_code(code, filename="utils.py")
    dja006_results = [r for r in results if "DJA006" in r[2]]
    assert len(dja006_results) == 1


def test_dja006_serializer_via_attribute_access():
    """Should flag serializer class when base is accessed via attribute."""
    code = """
from rest_framework import serializers

class MySerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = '__all__'
"""
    results = check_code(code, filename="views.py")
    dja006_results = [r for r in results if "DJA006" in r[2]]
    assert len(dja006_results) == 1


def test_dja006_serializer_with_full_path_attribute():
    """Should flag serializer when imported with full module path."""
    code = """
import rest_framework.serializers

class MySerializer(rest_framework.serializers.HyperlinkedModelSerializer):
    class Meta:
        model = User
        fields = '__all__'
"""
    results = check_code(code, filename="utils.py")
    dja006_results = [r for r in results if "DJA006" in r[2]]
    assert len(dja006_results) == 1


def test_dja006_negative_serializer_in_serializers_py():
    """Should NOT flag serializer class when in serializers.py file."""
    code = """
from rest_framework.serializers import ModelSerializer

class MySerializer(ModelSerializer):
    class Meta:
        model = User
        fields = '__all__'
"""
    results = check_code(code, filename="serializers.py")
    dja006_results = [r for r in results if "DJA006" in r[2]]
    assert len(dja006_results) == 0


def test_dja006_negative_serializer_package_custom_file():
    """Should NOT flag serializer class in serializers/custom.py (package location)."""
    code = """
from rest_framework.serializers import Serializer

class MySerializer(Serializer):
    name = CharField()
"""
    results = check_code(code, filename="myapp/serializers/custom.py")
    dja006_results = [r for r in results if "DJA006" in r[2]]
    assert len(dja006_results) == 0


def test_dja006_negative_serializer_package_init():
    """Should NOT flag serializer class in serializers/__init__.py (package location)."""
    code = """
from rest_framework.serializers import ModelSerializer

class MySerializer(ModelSerializer):
    class Meta:
        model = User
        fields = '__all__'
"""
    results = check_code(code, filename="myapp/serializers/__init__.py")
    dja006_results = [r for r in results if "DJA006" in r[2]]
    assert len(dja006_results) == 0


def test_dja006_negative_non_serializer_class():
    """Should NOT flag non-serializer classes regardless of filename."""
    code = """
class MyView:
    def get(self):
        pass

class MyModel:
    name = "test"
"""
    results = check_code(code, filename="views.py")
    dja006_results = [r for r in results if "DJA006" in r[2]]
    assert len(dja006_results) == 0


def test_dja006_negative_custom_base_class():
    """Should NOT flag class that subclasses non-serializer base."""
    code = """
class MyCustomBase:
    pass

class MyClass(MyCustomBase):
    def method(self):
        pass
"""
    results = check_code(code, filename="views.py")
    dja006_results = [r for r in results if "DJA006" in r[2]]
    assert len(dja006_results) == 0


def test_dja006_multiple_serializers_in_wrong_file():
    """Should flag multiple serializer classes in same file."""
    code = """
from rest_framework.serializers import Serializer, ModelSerializer

class MySerializer(Serializer):
    name = CharField()

class UserSerializer(ModelSerializer):
    class Meta:
        model = User
        fields = '__all__'
"""
    results = check_code(code, filename="views.py")
    dja006_results = [r for r in results if "DJA006" in r[2]]
    assert len(dja006_results) == 2


def test_dja006_serializers_plural_wrong_location():
    """Should flag serializer class in myserializers.py (doesn't match exactly)."""
    code = """
from rest_framework.serializers import Serializer

class MySerializer(Serializer):
    name = CharField()
"""
    results = check_code(code, filename="myapp/myserializers.py")
    dja006_results = [r for r in results if "DJA006" in r[2]]
    assert len(dja006_results) == 1
    assert "DJA006" in dja006_results[0][2]


def test_dja006_serializerz_directory_wrong_location():
    """Should flag serializer class in serializerz/ (not exact match)."""
    code = """
from rest_framework.serializers import ModelSerializer

class MySerializer(ModelSerializer):
    class Meta:
        model = User
        fields = '__all__'
"""
    results = check_code(code, filename="myapp/serializerz/custom.py")
    dja006_results = [r for r in results if "DJA006" in r[2]]
    assert len(dja006_results) == 1
    assert "DJA006" in dja006_results[0][2]
