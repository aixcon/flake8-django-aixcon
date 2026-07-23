"""Tests for W9001: FilterSet field not in Meta.model or defined as a filter method.

``django_filters`` isn't a dependency of this plugin's own environment, so astroid
can't infer real ``django_filters.FilterSet``/``Filter`` classes here. Each test
declares a local ``BaseFilterSet`` stub (the checker matches on ``"BaseFilterSet"``
appearing in an ancestor's qname) and plain ``Filter`` stand-ins so inference works.
"""

from .utils import lint_code

SYMBOL = "django-filterset"

FILTERSET_STUBS = """
class BaseFilterSet:
    pass

class FilterSet(BaseFilterSet):
    pass

class Filter:
    def __init__(self, *args, **kwargs):
        pass

class DateFilter(Filter):
    pass

class DateTimeFilter(Filter):
    pass

class CharFilter(Filter):
    pass
"""


def filterset_messages(results):
    return [m for m in results if m.msg_id == SYMBOL]


def test_w9001_negative_declared_filter_without_method_maps_to_model_field():
    """Should NOT flag a filter explicitly declared (e.g. for help_text) with no
    ``method=`` kwarg, as long as its name matches a real model field - django-filter
    applies the default field lookup in that case, no ``filter_<name>`` method needed."""
    code = (
        FILTERSET_STUBS
        + """
class Comment:
    analyzed_at = None
    task_id = None
    claimed_at = None

class CommentFilterSet(FilterSet):
    analyzed_at = DateTimeFilter(help_text="done at")
    task_id = CharFilter(help_text="task id")
    claimed_at = DateTimeFilter(help_text="claimed at")

    class Meta:
        model = Comment
        fields = ["analyzed_at", "task_id", "claimed_at"]
"""
    )
    results = lint_code(code)
    assert len(filterset_messages(results)) == 0


def test_w9001_declared_filter_with_missing_method():
    """Should flag a filter declared with an explicit ``method=`` that doesn't exist."""
    code = (
        FILTERSET_STUBS
        + """
class Comment:
    created_at = None

class CommentFilterSet(FilterSet):
    start_date = DateFilter(method="filter_start_date")

    class Meta:
        model = Comment
        fields = ["start_date"]
"""
    )
    results = lint_code(code)
    assert len(filterset_messages(results)) == 1


def test_w9001_negative_declared_filter_with_existing_method():
    """Should NOT flag a filter declared with an explicit ``method=`` that exists."""
    code = (
        FILTERSET_STUBS
        + """
class Comment:
    created_at = None

class CommentFilterSet(FilterSet):
    start_date = DateFilter(method="filter_start_date")

    def filter_start_date(self, queryset, name, value):
        return queryset

    class Meta:
        model = Comment
        fields = ["start_date"]
"""
    )
    results = lint_code(code)
    assert len(filterset_messages(results)) == 0


def test_w9001_undeclared_field_not_in_model():
    """Should flag a Meta.fields entry that is neither a model field nor a
    ``filter_<name>`` method and has no class-level filter declaration."""
    code = (
        FILTERSET_STUBS
        + """
class Comment:
    created_at = None

class CommentFilterSet(FilterSet):
    class Meta:
        model = Comment
        fields = ["created_at", "nonexistent"]
"""
    )
    results = lint_code(code)
    assert len(filterset_messages(results)) == 1


def test_w9001_negative_undeclared_field_in_model():
    """Should NOT flag a Meta.fields entry that matches a real model field."""
    code = (
        FILTERSET_STUBS
        + """
class Comment:
    created_at = None

class CommentFilterSet(FilterSet):
    class Meta:
        model = Comment
        fields = ["created_at"]
"""
    )
    results = lint_code(code)
    assert len(filterset_messages(results)) == 0


def test_w9001_negative_undeclared_field_with_filter_method():
    """Should NOT flag a Meta.fields entry backed by a conventionally-named
    ``filter_<name>`` method, even without a class-level filter declaration."""
    code = (
        FILTERSET_STUBS
        + """
class Comment:
    pass

class CommentFilterSet(FilterSet):
    def filter_search(self, queryset, name, value):
        return queryset

    class Meta:
        model = Comment
        fields = ["search"]
"""
    )
    results = lint_code(code)
    assert len(filterset_messages(results)) == 0


def test_w9001_negative_declared_filter_field_name_kwarg_renames_field():
    """Should NOT flag a Meta.fields entry whose class-level filter uses
    ``field_name=`` to point at a differently-named real model field (e.g. a
    ``<field>_gt``/``<field>_lt`` style alias for a lookup expression)."""
    code = (
        FILTERSET_STUBS
        + """
class NumberFilter(Filter):
    pass

class Video:
    view_count = None

class VideoFilterSet(FilterSet):
    view_count_gt = NumberFilter(field_name="view_count", lookup_expr="gt")

    class Meta:
        model = Video
        fields = ["view_count_gt"]
"""
    )
    results = lint_code(code)
    assert len(filterset_messages(results)) == 0


def test_w9001_negative_declared_filter_field_name_kwarg_relation_lookup():
    """Should NOT flag a Meta.fields entry whose class-level filter's
    ``field_name=`` traverses a relation (``related__attr``) - only the leading
    segment needs to be a real field on the FilterSet's own model."""
    code = (
        FILTERSET_STUBS
        + """
class Channel:
    region = None

class ChannelFilterSet(FilterSet):
    region = CharFilter(field_name="region__name")

    class Meta:
        model = Channel
        fields = ["region"]
"""
    )
    results = lint_code(code)
    assert len(filterset_messages(results)) == 0


def test_w9001_negative_foreign_key_id_attname():
    """Should NOT flag a Meta.fields entry for a foreign key's ``<field>_id``
    attname (Django exposes this accessor even though the model only declares
    the FK itself as ``<field>``)."""
    code = (
        FILTERSET_STUBS
        + """
class InFilter(Filter):
    pass

class Video:
    channel = None

class VideoFilterSet(FilterSet):
    channel_id = InFilter(field_name="channel_id", lookup_expr="in")

    class Meta:
        model = Video
        fields = ["channel_id"]
"""
    )
    results = lint_code(code)
    assert len(filterset_messages(results)) == 0


def test_w9001_declared_filter_field_name_kwarg_still_flags_bogus_field():
    """Should still flag a class-level filter whose ``field_name=`` points at a
    field that genuinely doesn't exist on the model."""
    code = (
        FILTERSET_STUBS
        + """
class Video:
    view_count = None

class VideoFilterSet(FilterSet):
    made_up = CharFilter(field_name="does_not_exist")

    class Meta:
        model = Video
        fields = ["made_up"]
"""
    )
    results = lint_code(code)
    assert len(filterset_messages(results)) == 1
