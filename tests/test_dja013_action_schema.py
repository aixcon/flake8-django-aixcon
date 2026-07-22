"""Tests for DJA013: ViewSet action method @extend_schema check."""

import ast

from flake8_django_aixcon.checks import DjangoAixconChecker


def check_code(code_str, filename="test.py"):
    """Parse code and run the checker with custom filename."""
    tree = ast.parse(code_str)
    checker = DjangoAixconChecker(tree=tree, filename=filename)
    return list(checker.run())


def test_dja013_extend_schema_on_list_action():
    """Should flag @extend_schema on list action method."""
    code = """
from rest_framework.viewsets import ModelViewSet
from drf_spectacular.utils import extend_schema

class MyViewSet(ModelViewSet):
    queryset = None
    serializer_class = None

    @extend_schema(summary="List items")
    def list(self, request):
        return super().list(request)
"""
    results = check_code(code)
    dja013_results = [r for r in results if "DJA013" in r[2]]
    assert len(dja013_results) == 1
    assert "DJA013" in dja013_results[0][2]


def test_dja013_extend_schema_on_create_action():
    """Should flag @extend_schema on create action method."""
    code = """
from rest_framework.viewsets import ModelViewSet
from drf_spectacular.utils import extend_schema

class MyViewSet(ModelViewSet):
    queryset = None
    serializer_class = None

    @extend_schema(summary="Create item")
    def create(self, request):
        return super().create(request)
"""
    results = check_code(code)
    dja013_results = [r for r in results if "DJA013" in r[2]]
    assert len(dja013_results) == 1


def test_dja013_extend_schema_on_retrieve_action():
    """Should flag @extend_schema on retrieve action method."""
    code = """
from rest_framework.viewsets import ModelViewSet
from drf_spectacular.utils import extend_schema

class MyViewSet(ModelViewSet):
    queryset = None
    serializer_class = None

    @extend_schema(summary="Retrieve item")
    def retrieve(self, request, pk=None):
        return super().retrieve(request, pk)
"""
    results = check_code(code)
    dja013_results = [r for r in results if "DJA013" in r[2]]
    assert len(dja013_results) == 1


def test_dja013_extend_schema_on_update_action():
    """Should flag @extend_schema on update action method."""
    code = """
from rest_framework.viewsets import ModelViewSet
from drf_spectacular.utils import extend_schema

class MyViewSet(ModelViewSet):
    queryset = None
    serializer_class = None

    @extend_schema(summary="Update item")
    def update(self, request, pk=None):
        return super().update(request, pk)
"""
    results = check_code(code)
    dja013_results = [r for r in results if "DJA013" in r[2]]
    assert len(dja013_results) == 1


def test_dja013_extend_schema_on_partial_update_action():
    """Should flag @extend_schema on partial_update action method."""
    code = """
from rest_framework.viewsets import ModelViewSet
from drf_spectacular.utils import extend_schema

class MyViewSet(ModelViewSet):
    queryset = None
    serializer_class = None

    @extend_schema(summary="Partially update item")
    def partial_update(self, request, pk=None):
        return super().partial_update(request, pk)
"""
    results = check_code(code)
    dja013_results = [r for r in results if "DJA013" in r[2]]
    assert len(dja013_results) == 1


def test_dja013_extend_schema_on_destroy_action():
    """Should flag @extend_schema on destroy action method."""
    code = """
from rest_framework.viewsets import ModelViewSet
from drf_spectacular.utils import extend_schema

class MyViewSet(ModelViewSet):
    queryset = None
    serializer_class = None

    @extend_schema(summary="Delete item")
    def destroy(self, request, pk=None):
        return super().destroy(request, pk)
"""
    results = check_code(code)
    dja013_results = [r for r in results if "DJA013" in r[2]]
    assert len(dja013_results) == 1


def test_dja013_extend_schema_on_custom_action():
    """Should flag @extend_schema on @action-decorated custom method."""
    code = """
from rest_framework.viewsets import ViewSet
from rest_framework.decorators import action
from drf_spectacular.utils import extend_schema

class MyViewSet(ViewSet):
    @extend_schema(summary="Custom action")
    @action(detail=False, methods=["post"])
    def custom_action(self, request):
        return Response({"status": "ok"})
"""
    results = check_code(code)
    dja013_results = [r for r in results if "DJA013" in r[2]]
    assert len(dja013_results) == 1


def test_dja013_extend_schema_stacked_with_other_decorator():
    """Should flag @extend_schema when stacked with other decorators."""
    code = """
from rest_framework.viewsets import ModelViewSet
from drf_spectacular.utils import extend_schema

def check_permission(func):
    return func

class MyViewSet(ModelViewSet):
    queryset = None
    serializer_class = None

    @check_permission
    @extend_schema(summary="List items")
    def list(self, request):
        return super().list(request)
"""
    results = check_code(code)
    dja013_results = [r for r in results if "DJA013" in r[2]]
    assert len(dja013_results) == 1


def test_dja013_multiple_violations_in_one_viewset():
    """Should flag all action methods with @extend_schema in one class."""
    code = """
from rest_framework.viewsets import ModelViewSet
from drf_spectacular.utils import extend_schema

class MyViewSet(ModelViewSet):
    queryset = None
    serializer_class = None

    @extend_schema(summary="List")
    def list(self, request):
        return super().list(request)

    @extend_schema(summary="Create")
    def create(self, request):
        return super().create(request)

    @extend_schema(summary="Retrieve")
    def retrieve(self, request, pk=None):
        return super().retrieve(request, pk)
"""
    results = check_code(code)
    dja013_results = [r for r in results if "DJA013" in r[2]]
    assert len(dja013_results) == 3


def test_dja013_negative_extend_schema_view_at_class_level():
    """Should NOT flag @extend_schema_view at class level."""
    code = """
from rest_framework.viewsets import ModelViewSet
from drf_spectacular.utils import extend_schema, extend_schema_view

@extend_schema_view(
    list=extend_schema(summary="List items"),
    create=extend_schema(summary="Create item"),
)
class MyViewSet(ModelViewSet):
    queryset = None
    serializer_class = None

    def list(self, request):
        return super().list(request)

    def create(self, request):
        return super().create(request)
"""
    results = check_code(code)
    dja013_results = [r for r in results if "DJA013" in r[2]]
    assert len(dja013_results) == 0


def test_dja013_negative_no_decorator():
    """Should NOT flag action method with no decorator."""
    code = """
from rest_framework.viewsets import ModelViewSet

class MyViewSet(ModelViewSet):
    queryset = None
    serializer_class = None

    def list(self, request):
        return super().list(request)

    def create(self, request):
        return super().create(request)
"""
    results = check_code(code)
    dja013_results = [r for r in results if "DJA013" in r[2]]
    assert len(dja013_results) == 0


def test_dja013_negative_apiview_with_extend_schema():
    """Should NOT flag @extend_schema on APIView (not a ViewSet)."""
    code = """
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema

class MyView(APIView):
    @extend_schema(summary="Get something")
    def get(self, request):
        return Response({})
"""
    results = check_code(code)
    dja013_results = [r for r in results if "DJA013" in r[2]]
    assert len(dja013_results) == 0


def test_dja013_negative_generic_apiview_with_extend_schema():
    """Should NOT flag @extend_schema on GenericAPIView (not a ViewSet)."""
    code = """
from rest_framework.generics import GenericAPIView
from drf_spectacular.utils import extend_schema

class MyView(GenericAPIView):
    queryset = None
    serializer_class = None

    @extend_schema(summary="Get list")
    def get(self, request):
        return self.list(request)
"""
    results = check_code(code)
    dja013_results = [r for r in results if "DJA013" in r[2]]
    assert len(dja013_results) == 0


def test_dja013_negative_helper_method_with_extend_schema():
    """Should NOT flag @extend_schema on non-action helper method."""
    code = """
from rest_framework.viewsets import ModelViewSet
from drf_spectacular.utils import extend_schema

class MyViewSet(ModelViewSet):
    queryset = None
    serializer_class = None

    @extend_schema(summary="Helper")
    def _helper_method(self, data):
        return data
"""
    results = check_code(code)
    dja013_results = [r for r in results if "DJA013" in r[2]]
    assert len(dja013_results) == 0


def test_dja013_viewset_via_attribute_access():
    """Should flag @extend_schema on action when ViewSet accessed via attribute."""
    code = """
from rest_framework import viewsets
from drf_spectacular.utils import extend_schema

class MyViewSet(viewsets.ModelViewSet):
    queryset = None
    serializer_class = None

    @extend_schema(summary="List items")
    def list(self, request):
        return super().list(request)
"""
    results = check_code(code)
    dja013_results = [r for r in results if "DJA013" in r[2]]
    assert len(dja013_results) == 1


def test_dja013_negative_custom_base_class_not_in_known_set():
    """Should NOT flag @extend_schema when base class is not one of the known DRF ViewSet names."""
    code = """
from drf_spectacular.utils import extend_schema

class MyBaseViewSet:
    pass

class MyViewSet(MyBaseViewSet):
    @extend_schema(summary="List items")
    def list(self, request):
        return []
"""
    results = check_code(code)
    dja013_results = [r for r in results if "DJA013" in r[2]]
    assert len(dja013_results) == 0


def test_dja013_negative_unknown_base_class():
    """Should NOT flag when base class is not one of the known DRF ViewSet names."""
    code = """
from drf_spectacular.utils import extend_schema

class ViewSetMixinHelper:
    pass

class MyView(ViewSetMixinHelper):
    @extend_schema(summary="Get something")
    def list(self, request):
        return []
"""
    results = check_code(code)
    dja013_results = [r for r in results if "DJA013" in r[2]]
    assert len(dja013_results) == 0


def test_dja013_readonly_modelviewset_with_extend_schema():
    """Should flag @extend_schema on ReadOnlyModelViewSet action (ends with ViewSet)."""
    code = """
from rest_framework.viewsets import ReadOnlyModelViewSet
from drf_spectacular.utils import extend_schema

class MyViewSet(ReadOnlyModelViewSet):
    queryset = None
    serializer_class = None

    @extend_schema(summary="List items")
    def list(self, request):
        return super().list(request)
"""
    results = check_code(code)
    dja013_results = [r for r in results if "DJA013" in r[2]]
    assert len(dja013_results) == 1


def test_dja013_action_decorator_variant_attribute_access():
    """Should flag @extend_schema on @action when action accessed via attribute."""
    code = """
from rest_framework.viewsets import ViewSet
from rest_framework import decorators
from drf_spectacular.utils import extend_schema

class MyViewSet(ViewSet):
    @extend_schema(summary="Custom action")
    @decorators.action(detail=False, methods=["post"])
    def custom_action(self, request):
        return Response({"status": "ok"})
"""
    results = check_code(code)
    dja013_results = [r for r in results if "DJA013" in r[2]]
    assert len(dja013_results) == 1


def test_dja013_negative_action_without_extend_schema():
    """Should NOT flag @action-decorated method without @extend_schema."""
    code = """
from rest_framework.viewsets import ViewSet
from rest_framework.decorators import action

class MyViewSet(ViewSet):
    @action(detail=False, methods=["post"])
    def custom_action(self, request):
        return Response({"status": "ok"})
"""
    results = check_code(code)
    dja013_results = [r for r in results if "DJA013" in r[2]]
    assert len(dja013_results) == 0


def test_dja013_plain_class_with_extend_schema():
    """Should NOT flag @extend_schema on plain class method (not a ViewSet)."""
    code = """
from drf_spectacular.utils import extend_schema

class MyClass:
    @extend_schema(summary="Do something")
    def list(self):
        return []
"""
    results = check_code(code)
    dja013_results = [r for r in results if "DJA013" in r[2]]
    assert len(dja013_results) == 0
