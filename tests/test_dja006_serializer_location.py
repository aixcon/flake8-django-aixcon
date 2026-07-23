"""Tests for DJA006: serializer class location check."""

from .utils import lint_code, messages_for


def test_dja006_serializer_in_wrong_file():
    """Should flag Serializer class in non-serializers.py file."""
    code = """
from rest_framework.serializers import Serializer

class MySerializer(Serializer):
    name = CharField()
"""
    results = lint_code(code, filename="views.py")
    assert len(messages_for(results, "DJA006")) == 1


def test_dja006_model_serializer_in_wrong_file():
    """Should flag ModelSerializer class in non-serializers.py file."""
    code = """
from rest_framework.serializers import ModelSerializer

class UserSerializer(ModelSerializer):
    class Meta:
        model = User
        fields = '__all__'
"""
    results = lint_code(code, filename="views.py")
    assert len(messages_for(results, "DJA006")) == 1


def test_dja006_hyperlinked_model_serializer_in_wrong_file():
    """Should flag HyperlinkedModelSerializer class in non-serializers.py file."""
    code = """
from rest_framework.serializers import HyperlinkedModelSerializer

class UserSerializer(HyperlinkedModelSerializer):
    class Meta:
        model = User
        fields = '__all__'
"""
    results = lint_code(code, filename="models.py")
    assert len(messages_for(results, "DJA006")) == 1


def test_dja006_list_serializer_in_wrong_file():
    """Should flag ListSerializer class in non-serializers.py file."""
    code = """
from rest_framework.serializers import ListSerializer

class MyListSerializer(ListSerializer):
    def to_representation(self, data):
        return super().to_representation(data)
"""
    results = lint_code(code, filename="utils.py")
    assert len(messages_for(results, "DJA006")) == 1


def test_dja006_serializer_via_attribute_access():
    """Should flag serializer class when base is accessed via attribute."""
    code = """
from rest_framework import serializers

class MySerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = '__all__'
"""
    results = lint_code(code, filename="views.py")
    assert len(messages_for(results, "DJA006")) == 1


def test_dja006_serializer_with_full_path_attribute():
    """Should flag serializer when imported with full module path."""
    code = """
import rest_framework.serializers

class MySerializer(rest_framework.serializers.HyperlinkedModelSerializer):
    class Meta:
        model = User
        fields = '__all__'
"""
    results = lint_code(code, filename="utils.py")
    assert len(messages_for(results, "DJA006")) == 1


def test_dja006_negative_serializer_in_serializers_py():
    """Should NOT flag serializer class when in serializers.py file."""
    code = """
from rest_framework.serializers import ModelSerializer

class MySerializer(ModelSerializer):
    class Meta:
        model = User
        fields = '__all__'
"""
    results = lint_code(code, filename="serializers.py")
    assert len(messages_for(results, "DJA006")) == 0


def test_dja006_negative_serializer_package_custom_file():
    """Should NOT flag serializer class in serializers/custom.py (package location)."""
    code = """
from rest_framework.serializers import Serializer

class MySerializer(Serializer):
    name = CharField()
"""
    results = lint_code(code, filename="myapp/serializers/custom.py")
    assert len(messages_for(results, "DJA006")) == 0


def test_dja006_negative_serializer_package_init():
    """Should NOT flag serializer class in serializers/__init__.py (package location)."""
    code = """
from rest_framework.serializers import ModelSerializer

class MySerializer(ModelSerializer):
    class Meta:
        model = User
        fields = '__all__'
"""
    results = lint_code(code, filename="myapp/serializers/__init__.py")
    assert len(messages_for(results, "DJA006")) == 0


def test_dja006_negative_non_serializer_class():
    """Should NOT flag non-serializer classes regardless of filename."""
    code = """
class MyView:
    def get(self):
        pass

class MyModel:
    name = "test"
"""
    results = lint_code(code, filename="views.py")
    assert len(messages_for(results, "DJA006")) == 0


def test_dja006_negative_custom_base_class():
    """Should NOT flag class that subclasses non-serializer base."""
    code = """
class MyCustomBase:
    pass

class MyClass(MyCustomBase):
    def method(self):
        pass
"""
    results = lint_code(code, filename="views.py")
    assert len(messages_for(results, "DJA006")) == 0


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
    results = lint_code(code, filename="views.py")
    assert len(messages_for(results, "DJA006")) == 2


def test_dja006_serializers_plural_wrong_location():
    """Should flag serializer class in myserializers.py (doesn't match exactly)."""
    code = """
from rest_framework.serializers import Serializer

class MySerializer(Serializer):
    name = CharField()
"""
    results = lint_code(code, filename="myapp/myserializers.py")
    assert len(messages_for(results, "DJA006")) == 1


def test_dja006_serializerz_directory_wrong_location():
    """Should flag serializer class in serializerz/ (not exact match)."""
    code = """
from rest_framework.serializers import ModelSerializer

class MySerializer(ModelSerializer):
    class Meta:
        model = User
        fields = '__all__'
"""
    results = lint_code(code, filename="myapp/serializerz/custom.py")
    assert len(messages_for(results, "DJA006")) == 1
