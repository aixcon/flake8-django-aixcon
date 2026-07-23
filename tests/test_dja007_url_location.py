"""Tests for DJA007: URL pattern registration location check."""

from .utils import lint_code, messages_for


def test_dja007_path_in_wrong_file():
    """Should flag path() call in non-urls*.py file."""
    code = """
from django.urls import path

urlpatterns = [
    path('users/', views.user_list),
]
"""
    results = lint_code(code, filename="views.py")
    assert len(messages_for(results, "DJA007")) == 1


def test_dja007_re_path_in_wrong_file():
    """Should flag re_path() call in non-urls*.py file."""
    code = """
from django.urls import re_path

urlpatterns = [
    re_path(r'^users/(?P<id>\\d+)/$', views.user_detail),
]
"""
    results = lint_code(code, filename="models.py")
    assert len(messages_for(results, "DJA007")) == 1


def test_dja007_include_in_wrong_file():
    """Should flag include() call in non-urls*.py file."""
    code = """
from django.urls import include

urlpatterns = [
    include('myapp.urls'),
]
"""
    results = lint_code(code, filename="views.py")
    assert len(messages_for(results, "DJA007")) == 1


def test_dja007_path_via_attribute_access():
    """Should flag path() when accessed via module."""
    code = """
from django import urls

urlpatterns = [
    urls.path('users/', views.user_list),
]
"""
    results = lint_code(code, filename="views.py")
    assert len(messages_for(results, "DJA007")) == 1


def test_dja007_path_with_full_path_attribute():
    """Should flag path() when imported with full module path."""
    code = """
import django.urls

urlpatterns = [
    django.urls.path('users/', views.user_list),
]
"""
    results = lint_code(code, filename="serializers.py")
    assert len(messages_for(results, "DJA007")) == 1


def test_dja007_negative_path_in_urls_py():
    """Should NOT flag path() call when in urls.py file."""
    code = """
from django.urls import path

urlpatterns = [
    path('users/', views.user_list),
]
"""
    results = lint_code(code, filename="urls.py")
    assert len(messages_for(results, "DJA007")) == 0


def test_dja007_urls_v2_py_not_allowed():
    """Should flag path() call when in urls_v2.py file (not exact 'urls.py')."""
    code = """
from django.urls import path

urlpatterns = [
    path('users/', views.user_list),
]
"""
    results = lint_code(code, filename="urls_v2.py")
    assert len(messages_for(results, "DJA007")) == 1


def test_dja007_urls_live_py_not_allowed():
    """Should flag path() call when in urls_live.py file (not exact 'urls.py')."""
    code = """
from django.urls import path

urlpatterns = [
    path('broadcast/', views.live_view),
]
"""
    results = lint_code(code, filename="urls_live.py")
    assert len(messages_for(results, "DJA007")) == 1


def test_dja007_urls_vod_py_not_allowed():
    """Should flag re_path() call when in urls_vod.py file (not exact 'urls.py')."""
    code = """
from django.urls import re_path

urlpatterns = [
    re_path(r'^vod/', views.vod_view),
]
"""
    results = lint_code(code, filename="urls_vod.py")
    assert len(messages_for(results, "DJA007")) == 1


def test_dja007_negative_path_in_urls_package():
    """Should NOT flag path() call when in urls/custom.py (package location)."""
    code = """
from django.urls import path

urlpatterns = [
    path('users/', views.user_list),
]
"""
    results = lint_code(code, filename="myapp/urls/custom.py")
    assert len(messages_for(results, "DJA007")) == 0


def test_dja007_negative_path_in_urls_package_init():
    """Should NOT flag path() call when in urls/__init__.py (package location)."""
    code = """
from django.urls import include

urlpatterns = [
    path('api/', include('myapp.urls')),
]
"""
    results = lint_code(code, filename="myapp/urls/__init__.py")
    assert len(messages_for(results, "DJA007")) == 0


def test_dja007_urls_v2_package_not_allowed():
    """Should flag path() call when in urls_v2/video.py (not exact 'urls/' package)."""
    code = """
from django.urls import path

urlpatterns = [
    path('video/', views.video_list),
]
"""
    results = lint_code(code, filename="broadcasting/urls_v2/video.py")
    assert len(messages_for(results, "DJA007")) == 1


def test_dja007_negative_unrelated_function_call():
    """Should NOT flag calls to unrelated functions."""
    code = """
def my_custom_router(x):
    return x

def view_decorator(x):
    return x

urlpatterns = [
    my_custom_router('users/'),
    view_decorator('something'),
]
"""
    results = lint_code(code, filename="views.py")
    assert len(messages_for(results, "DJA007")) == 0


def test_dja007_multiple_path_calls_in_wrong_file():
    """Should flag multiple path/re_path/include calls in same file."""
    code = """
from django.urls import path, re_path, include

urlpatterns = [
    path('users/', views.user_list),
    re_path(r'^posts/', views.post_list),
    include('myapp.urls'),
]
"""
    results = lint_code(code, filename="views.py")
    assert len(messages_for(results, "DJA007")) == 3


def test_dja007_myurls_py_wrong_location():
    """Should flag path() in myurls.py (doesn't start with 'urls')."""
    code = """
from django.urls import path

urlpatterns = [
    path('users/', views.user_list),
]
"""
    results = lint_code(code, filename="myapp/myurls.py")
    assert len(messages_for(results, "DJA007")) == 1


def test_dja007_urls_without_py_extension():
    """Should flag path() in file named 'urls' without .py extension."""
    code = """
from django.urls import path

urlpatterns = [
    path('users/', views.user_list),
]
"""
    results = lint_code(code, filename="urls")
    assert len(messages_for(results, "DJA007")) == 1


def test_dja007_urls_video_py_not_allowed():
    """Should flag path() in urls_video.py file (not exact 'urls.py')."""
    code = """
from django.urls import path

urlpatterns = [
    path('videos/', views.video_list),
]
"""
    results = lint_code(code, filename="urls_video.py")
    assert len(messages_for(results, "DJA007")) == 1


def test_dja007_urls_root_py_not_allowed():
    """Should flag path() and include() in urls_root.py file (not exact 'urls.py')."""
    code = """
from django.urls import path, include

urlpatterns = [
    path('api/', include('myapp.urls')),
]
"""
    results = lint_code(code, filename="urls_root.py")
    assert len(messages_for(results, "DJA007")) == 2
