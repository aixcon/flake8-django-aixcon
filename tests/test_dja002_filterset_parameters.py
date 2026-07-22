"""Tests for DJA002: FilterSet passed directly to parameters= instead of via filterset_to_parameters()"""

import ast
from flake8_django_aixcon.checks import DjangoAixconChecker


def check_code(code_str):
    """Parse code and run the checker."""
    tree = ast.parse(code_str)
    checker = DjangoAixconChecker(tree=tree, filename="test.py")
    return list(checker.run())


def test_dja002_filterset_in_parameters_list():
    """Should flag FilterSet class directly in parameters list"""
    code = """
from drf_spectacular.utils import extend_schema

@extend_schema(
    parameters=[MyFilterSet],
)
def get(self, request):
    pass
"""
    results = check_code(code)
    dja002_results = [r for r in results if "DJA002" in r[2]]
    assert len(dja002_results) == 1, (
        f"Expected 1 DJA002 violation, got {len(dja002_results)}"
    )


def test_dja002_multiple_filtersets_in_list():
    """Should flag multiple FilterSet classes in parameters list"""
    code = """
from drf_spectacular.utils import extend_schema

@extend_schema(
    parameters=[
        MyFilterSet,
        AnotherFilterSet,
    ],
)
def get(self, request):
    pass
"""
    results = check_code(code)
    dja002_results = [r for r in results if "DJA002" in r[2]]
    assert len(dja002_results) == 2, (
        f"Expected 2 DJA002 violations, got {len(dja002_results)}"
    )


def test_dja002_filter_class_directly_as_parameters():
    """Should flag Filter class when used directly as parameters value (not in list)"""
    code = """
from drf_spectacular.utils import extend_schema

@extend_schema(parameters=MyFilter)
def get(self, request):
    pass
"""
    results = check_code(code)
    dja002_results = [r for r in results if "DJA002" in r[2]]
    assert len(dja002_results) == 1, (
        f"Expected 1 DJA002 violation, got {len(dja002_results)}"
    )


def test_dja002_negative_filterset_to_parameters():
    """Should NOT flag filterset_to_parameters(MyFilterSet) - correct pattern"""
    code = """
from drf_spectacular.utils import extend_schema
from my_app.utils import filterset_to_parameters

@extend_schema(
    parameters=filterset_to_parameters(MyFilterSet),
)
def get(self, request):
    pass
"""
    results = check_code(code)
    dja002_results = [r for r in results if "DJA002" in r[2]]
    assert len(dja002_results) == 0, "Should not flag filterset_to_parameters() call"


def test_dja002_negative_with_openapiparameter():
    """Should NOT flag OpenApiParameter objects in parameters list"""
    code = """
from drf_spectacular.utils import extend_schema, OpenApiParameter

@extend_schema(
    parameters=[
        OpenApiParameter(name="page", type=int),
        OpenApiParameter(name="size", type=int),
    ],
)
def get(self, request):
    pass
"""
    results = check_code(code)
    dja002_results = [r for r in results if "DJA002" in r[2]]
    assert len(dja002_results) == 0, "Should not flag OpenApiParameter objects"


def test_dja002_negative_serializer_in_parameters():
    """Should NOT flag Serializer in parameters (drf-spectacular accepts it)"""
    code = """
from drf_spectacular.utils import extend_schema

class QuerySerializer:
    pass

@extend_schema(
    parameters=[QuerySerializer],
)
def get(self, request):
    pass
"""
    results = check_code(code)
    dja002_results = [r for r in results if "DJA002" in r[2]]
    # Serializer pattern is less obvious, so conservative to not flag non-Filter/FilterSet
    assert len(dja002_results) == 0, "Should not flag non-FilterSet classes"


def test_dja002_mixed_correct_and_incorrect():
    """Should flag only the FilterSet, not filterset_to_parameters() call"""
    code = """
from drf_spectacular.utils import extend_schema
from my_app.utils import filterset_to_parameters

@extend_schema(
    parameters=[
        *filterset_to_parameters(GoodFilterSet),
        BadFilterSet,
    ],
)
def get(self, request):
    pass
"""
    results = check_code(code)
    dja002_results = [r for r in results if "DJA002" in r[2]]
    assert len(dja002_results) == 1, (
        f"Expected 1 DJA002 violation (BadFilterSet), got {len(dja002_results)}"
    )


def test_dja002_negative_no_extend_schema():
    """Should NOT flag FilterSet outside of @extend_schema"""
    code = """
class MyView:
    filterset_class = MyFilterSet
"""
    results = check_code(code)
    dja002_results = [r for r in results if "DJA002" in r[2]]
    assert len(dja002_results) == 0, "Should not flag FilterSet outside @extend_schema"
