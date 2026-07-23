"""Tests for DJA015: return Response(..., status=...) must have its status code
declared in the action's @extend_schema(responses={...})."""

from .utils import lint_code, messages_for


def test_dja015_undocumented_error_statuses():
    """Should flag both the 500 and 400 status returns from the user's example."""
    code = """
from rest_framework import status
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from drf_spectacular.utils import extend_schema, extend_schema_view

@extend_schema_view(
    list=extend_schema(responses={200: None}),
)
class MyViewSet(ModelViewSet):
    queryset = None
    serializer_class = None

    def list(self, request):
        try:
            return super().list(request)
        except ValueError as e:
            return Response(
                {"error": f"bad param: {e!s}"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        except Exception:
            return Response(
                {"error": "server error"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
"""
    results = lint_code(code)
    assert len(messages_for(results, "DJA015")) == 2


def test_dja015_negative_all_statuses_documented():
    """Should NOT flag when every returned status is declared in responses={...}."""
    code = """
from rest_framework import status
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from drf_spectacular.utils import extend_schema, extend_schema_view

@extend_schema_view(
    list=extend_schema(responses={
        200: None,
        400: None,
        500: None,
    }),
)
class MyViewSet(ModelViewSet):
    queryset = None
    serializer_class = None

    def list(self, request):
        try:
            return super().list(request)
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception:
            return Response({"error": "oops"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
"""
    results = lint_code(code)
    assert len(messages_for(results, "DJA015")) == 0


def test_dja015_negative_bare_int_status_matches_dict_int_key():
    """Bare int status= should match a bare int key in responses={...}."""
    code = """
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from drf_spectacular.utils import extend_schema, extend_schema_view

@extend_schema_view(
    create=extend_schema(responses={201: None, 400: None}),
)
class MyViewSet(ModelViewSet):
    queryset = None
    serializer_class = None

    def create(self, request):
        if not request.data:
            return Response({"error": "empty"}, status=400)
        return Response({"ok": True}, status=201)
"""
    results = lint_code(code)
    assert len(messages_for(results, "DJA015")) == 0


def test_dja015_shared_class_level_extend_schema_applies_to_every_action():
    """A shared class-level @extend_schema(responses={...}) should cover all actions."""
    code = """
from rest_framework import status
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from drf_spectacular.utils import extend_schema

@extend_schema(responses={200: None, 404: None})
class MyViewSet(ModelViewSet):
    queryset = None
    serializer_class = None

    def retrieve(self, request, pk=None):
        return Response({"error": "not found"}, status=status.HTTP_404_NOT_FOUND)

    def list(self, request):
        return Response({"error": "boom"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
"""
    results = lint_code(code)
    messages = messages_for(results, "DJA015")
    assert len(messages) == 1
    assert messages[0].line == 16


def test_dja015_negative_action_not_documented_at_all_is_skipped():
    """An action absent from @extend_schema_view (and with no shared class-level
    @extend_schema) has nothing to compare against, so it should not be flagged --
    that gap belongs to DJA014, not this rule."""
    code = """
from rest_framework import status
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from drf_spectacular.utils import extend_schema, extend_schema_view

@extend_schema_view(
    list=extend_schema(responses={200: None}),
)
class MyViewSet(ModelViewSet):
    queryset = None
    serializer_class = None

    def list(self, request):
        return super().list(request)

    def create(self, request):
        return Response({"error": "boom"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
"""
    results = lint_code(code)
    assert len(messages_for(results, "DJA015")) == 0


def test_dja015_negative_default_status_return_not_checked():
    """A return with no explicit status= kwarg (implicit 200) is never checked."""
    code = """
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from drf_spectacular.utils import extend_schema, extend_schema_view

@extend_schema_view(
    list=extend_schema(responses={}),
)
class MyViewSet(ModelViewSet):
    queryset = None
    serializer_class = None

    def list(self, request):
        return Response({"ok": True})
"""
    results = lint_code(code)
    assert len(messages_for(results, "DJA015")) == 0


def test_dja015_negative_non_viewset_class_is_skipped():
    """Should NOT flag on a plain APIView (not a ViewSetMixin subclass)."""
    code = """
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema

@extend_schema(responses={200: None})
class MyView(APIView):
    def get(self, request):
        return Response({"error": "boom"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
"""
    results = lint_code(code)
    assert len(messages_for(results, "DJA015")) == 0


def test_dja015_custom_action_matched_by_name_in_extend_schema_view():
    """A custom @action-decorated method should be matched by its method name key
    in @extend_schema_view(...)."""
    code = """
from rest_framework import status
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet
from rest_framework.decorators import action
from drf_spectacular.utils import extend_schema, extend_schema_view

@extend_schema_view(
    custom_action=extend_schema(responses={200: None, 400: None}),
)
class MyViewSet(ViewSet):
    @action(detail=False, methods=["post"])
    def custom_action(self, request):
        return Response({"error": "boom"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
"""
    results = lint_code(code)
    assert len(messages_for(results, "DJA015")) == 1
