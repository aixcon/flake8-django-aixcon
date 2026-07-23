"""Tests for DJA005: view class location check."""

from .utils import lint_code, messages_for


def test_dja005_apiview_in_wrong_file():
    """Should flag APIView class in non-views.py file."""
    code = """
from rest_framework.views import APIView

class MyView(APIView):
    def get(self, request):
        return Response({})
"""
    results = lint_code(code, filename="models.py")
    assert len(messages_for(results, "DJA005")) == 1


def test_dja005_generic_apiview_in_wrong_file():
    """Should flag GenericAPIView class in non-views.py file."""
    code = """
from rest_framework.generics import GenericAPIView

class MyView(GenericAPIView):
    queryset = None
    serializer_class = None
"""
    results = lint_code(code, filename="serializers.py")
    assert len(messages_for(results, "DJA005")) == 1


def test_dja005_modelviewset_in_wrong_file():
    """Should flag ModelViewSet class in non-views.py file."""
    code = """
from rest_framework.viewsets import ModelViewSet

class MyViewSet(ModelViewSet):
    queryset = None
    serializer_class = None
"""
    results = lint_code(code, filename="serializers.py")
    assert len(messages_for(results, "DJA005")) == 1


def test_dja005_viewset_in_wrong_file():
    """Should flag ViewSet class in non-views.py file."""
    code = """
from rest_framework.viewsets import ViewSet

class MyViewSet(ViewSet):
    def list(self, request):
        return Response([])
"""
    results = lint_code(code, filename="utils.py")
    assert len(messages_for(results, "DJA005")) == 1


def test_dja005_generic_viewset_in_wrong_file():
    """Should flag GenericViewSet class in non-views.py file."""
    code = """
from rest_framework.viewsets import GenericViewSet

class MyViewSet(GenericViewSet):
    queryset = None
"""
    results = lint_code(code, filename="models.py")
    assert len(messages_for(results, "DJA005")) == 1


def test_dja005_readonly_modelviewset_in_wrong_file():
    """Should flag ReadOnlyModelViewSet class in non-views.py file."""
    code = """
from rest_framework.viewsets import ReadOnlyModelViewSet

class MyViewSet(ReadOnlyModelViewSet):
    queryset = None
    serializer_class = None
"""
    results = lint_code(code, filename="forms.py")
    assert len(messages_for(results, "DJA005")) == 1


def test_dja005_view_via_attribute_access():
    """Should flag view class when base is accessed via attribute."""
    code = """
from rest_framework import views

class MyView(views.APIView):
    def get(self, request):
        return Response({})
"""
    results = lint_code(code, filename="models.py")
    assert len(messages_for(results, "DJA005")) == 1


def test_dja005_view_with_full_path_attribute():
    """Should flag view when imported with full module path."""
    code = """
import rest_framework.views

class MyView(rest_framework.views.APIView):
    def get(self, request):
        return Response({})
"""
    results = lint_code(code, filename="serializers.py")
    assert len(messages_for(results, "DJA005")) == 1


def test_dja005_negative_view_in_views_py():
    """Should NOT flag view class when in views.py file."""
    code = """
from rest_framework.views import APIView

class MyView(APIView):
    def get(self, request):
        return Response({})
"""
    results = lint_code(code, filename="views.py")
    assert len(messages_for(results, "DJA005")) == 0


def test_dja005_negative_non_view_class():
    """Should NOT flag non-view classes regardless of filename."""
    code = """
class MyModel:
    name = "test"

class MySerializer:
    pass
"""
    results = lint_code(code, filename="models.py")
    assert len(messages_for(results, "DJA005")) == 0


def test_dja005_negative_custom_base_class():
    """Should NOT flag class that subclasses non-view base."""
    code = """
class MyCustomBase:
    pass

class MyClass(MyCustomBase):
    def method(self):
        pass
"""
    results = lint_code(code, filename="models.py")
    assert len(messages_for(results, "DJA005")) == 0


def test_dja005_multiple_view_classes_in_wrong_file():
    """Should flag multiple view classes in same file."""
    code = """
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet

class MyView(APIView):
    def get(self, request):
        return Response({})

class MyViewSet(ModelViewSet):
    queryset = None
    serializer_class = None
"""
    results = lint_code(code, filename="serializers.py")
    assert len(messages_for(results, "DJA005")) == 2


def test_dja005_negative_view_package_custom_file():
    """Should NOT flag view class in views/custom.py (package location)."""
    code = """
from rest_framework.views import APIView

class MyView(APIView):
    def get(self, request):
        return Response({})
"""
    results = lint_code(code, filename="myapp/views/custom.py")
    assert len(messages_for(results, "DJA005")) == 0


def test_dja005_negative_view_package_init():
    """Should NOT flag view class in views/__init__.py (package location)."""
    code = """
from rest_framework.viewsets import ModelViewSet

class MyViewSet(ModelViewSet):
    queryset = None
    serializer_class = None
"""
    results = lint_code(code, filename="myapp/views/__init__.py")
    assert len(messages_for(results, "DJA005")) == 0


def test_dja005_negative_nested_view_package():
    """Should NOT flag view class in deeply nested views package."""
    code = """
from rest_framework.views import APIView

class MyView(APIView):
    def get(self, request):
        return Response({})
"""
    results = lint_code(code, filename="apps/myapp/views/base.py")
    assert len(messages_for(results, "DJA005")) == 0


def test_dja005_view_bare_filename():
    """Should NOT flag view class in bare views.py (no directory path)."""
    code = """
from rest_framework.views import APIView

class MyView(APIView):
    def get(self, request):
        return Response({})
"""
    results = lint_code(code, filename="views.py")
    assert len(messages_for(results, "DJA005")) == 0


def test_dja005_viewsets_plural_wrong_location():
    """Should flag view class in viewsets/ (plural) — not the exact package name."""
    code = """
from rest_framework.viewsets import ModelViewSet

class MyViewSet(ModelViewSet):
    queryset = None
    serializer_class = None
"""
    results = lint_code(code, filename="myapp/viewsets/custom.py")
    assert len(messages_for(results, "DJA005")) == 1


def test_dja005_view_in_models_still_flagged():
    """Should still flag view class in models.py (existing violation case)."""
    code = """
from rest_framework.views import APIView

class MyView(APIView):
    def get(self, request):
        return Response({})
"""
    results = lint_code(code, filename="models.py")
    assert len(messages_for(results, "DJA005")) == 1
