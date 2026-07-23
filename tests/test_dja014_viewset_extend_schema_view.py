"""Tests for DJA014: ViewSetMixin subclass must use @extend_schema_view (or a
class-level @extend_schema)."""

from .utils import lint_code, messages_for


def test_dja014_modelviewset_without_decorator():
    """Should flag a ModelViewSet with no @extend_schema_view decorator."""
    code = """
from rest_framework.viewsets import ModelViewSet

class MyViewSet(ModelViewSet):
    queryset = None
    serializer_class = None
"""
    results = lint_code(code)
    assert len(messages_for(results, "DJA014")) == 1


def test_dja014_viewset_without_decorator():
    """Should flag a plain ViewSet with no @extend_schema_view decorator."""
    code = """
from rest_framework.viewsets import ViewSet

class MyViewSet(ViewSet):
    def list(self, request):
        return []
"""
    results = lint_code(code)
    assert len(messages_for(results, "DJA014")) == 1


def test_dja014_inline_extend_schema_does_not_satisfy_the_rule():
    """Should still flag a ViewSet documented inline via @extend_schema on methods."""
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
    results = lint_code(code)
    assert len(messages_for(results, "DJA014")) == 1


def test_dja014_negative_extend_schema_view_at_class_level():
    """Should NOT flag a ViewSet decorated with @extend_schema_view."""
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
"""
    results = lint_code(code)
    assert len(messages_for(results, "DJA014")) == 0


def test_dja014_negative_class_level_extend_schema_for_tags_only():
    """Should NOT flag a ViewSet decorated with a plain class-level @extend_schema
    (e.g. just to set shared tags=[...] without per-action docs)."""
    code = """
from rest_framework import viewsets
from rest_framework.mixins import ListModelMixin, RetrieveModelMixin
from drf_spectacular.utils import extend_schema

@extend_schema(tags=["Region"])
class RegionCategoryViewSet(
    viewsets.GenericViewSet,
    ListModelMixin,
    RetrieveModelMixin,
):
    serializer_class = None
"""
    results = lint_code(code)
    assert len(messages_for(results, "DJA014")) == 0


def test_dja014_negative_viewset_via_attribute_access():
    """Should NOT flag when @extend_schema_view is accessed via module attribute."""
    code = """
from rest_framework import viewsets
import drf_spectacular.utils as spectacular

@spectacular.extend_schema_view(
    list=spectacular.extend_schema(summary="List items"),
)
class MyViewSet(viewsets.ModelViewSet):
    queryset = None
    serializer_class = None
"""
    results = lint_code(code)
    assert len(messages_for(results, "DJA014")) == 0


def test_dja014_negative_apiview_not_a_viewset():
    """Should NOT flag a plain APIView (not a ViewSetMixin subclass)."""
    code = """
from rest_framework.views import APIView

class MyView(APIView):
    def get(self, request):
        return Response({})
"""
    results = lint_code(code)
    assert len(messages_for(results, "DJA014")) == 0


def test_dja014_negative_generic_apiview_not_a_viewset():
    """Should NOT flag a GenericAPIView (not a ViewSetMixin subclass)."""
    code = """
from rest_framework.generics import GenericAPIView

class MyView(GenericAPIView):
    queryset = None
    serializer_class = None

    def get(self, request):
        return self.list(request)
"""
    results = lint_code(code)
    assert len(messages_for(results, "DJA014")) == 0


def test_dja014_negative_custom_base_class_not_in_known_set():
    """Should NOT flag when the base class is not one of the known DRF ViewSet names
    (matches DJA013's convention of matching direct base names only, without needing
    real inference of the rest_framework package)."""
    code = """
class BaseAuditedViewSet:
    pass

class MyViewSet(BaseAuditedViewSet):
    queryset = None
    serializer_class = None
"""
    results = lint_code(code)
    assert len(messages_for(results, "DJA014")) == 0
