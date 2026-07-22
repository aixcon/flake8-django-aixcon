"""Tests for DJA008: view/serializer/url/pagination module location check."""

import ast

from flake8_django_aixcon.checks import DjangoAixconChecker


def check_code_at_path(code_str, filepath):
    """Parse code and run the checker with real filepath."""
    tree = ast.parse(code_str)
    checker = DjangoAixconChecker(tree=tree, filename=filepath)
    return list(checker.run())


def test_dja008_violation_views_nested_under_app(tmp_path):
    """Should flag views.py nested under another directory when app root exists elsewhere."""
    # Create: tmp_path/broadcasting/apps.py (the app root)
    app_root = tmp_path / "broadcasting"
    app_root.mkdir()
    (app_root / "apps.py").write_text("")

    # Create: tmp_path/broadcasting/studio_state/views.py (nested, violation)
    nested_dir = app_root / "studio_state"
    nested_dir.mkdir()
    views_file = nested_dir / "views.py"
    views_file.write_text("# dummy code")

    code = "# dummy view module"
    results = check_code_at_path(code, str(views_file))
    dja008_results = [r for r in results if "DJA008" in r[2]]
    assert len(dja008_results) == 1
    assert "DJA008" in dja008_results[0][2]


def test_dja008_violation_serializers_nested_under_app(tmp_path):
    """Should flag serializers.py nested under another directory when app root exists."""
    # Create: tmp_path/healthcare/apps.py
    app_root = tmp_path / "healthcare"
    app_root.mkdir()
    (app_root / "apps.py").write_text("")

    # Create: tmp_path/healthcare/external/serializers.py
    nested_dir = app_root / "external"
    nested_dir.mkdir()
    serializers_file = nested_dir / "serializers.py"
    serializers_file.write_text("# dummy serializer module")

    code = "# dummy"
    results = check_code_at_path(code, str(serializers_file))
    dja008_results = [r for r in results if "DJA008" in r[2]]
    assert len(dja008_results) == 1


def test_dja008_violation_urls_nested_under_app(tmp_path):
    """Should flag urls.py nested under another directory when app root exists."""
    # Create: tmp_path/lifecare/apps.py
    app_root = tmp_path / "lifecare"
    app_root.mkdir()
    (app_root / "apps.py").write_text("")

    # Create: tmp_path/lifecare/external/urls.py
    nested_dir = app_root / "external"
    nested_dir.mkdir()
    urls_file = nested_dir / "urls.py"
    urls_file.write_text("# dummy urls")

    code = "# dummy"
    results = check_code_at_path(code, str(urls_file))
    dja008_results = [r for r in results if "DJA008" in r[2]]
    assert len(dja008_results) == 1


def test_dja008_violation_pagination_nested_under_app(tmp_path):
    """Should flag pagination.py nested under another directory when app root exists."""
    # Create: tmp_path/promo/apps.py
    app_root = tmp_path / "promo"
    app_root.mkdir()
    (app_root / "apps.py").write_text("")

    # Create: tmp_path/promo/external/pagination.py
    nested_dir = app_root / "external"
    nested_dir.mkdir()
    pagination_file = nested_dir / "pagination.py"
    pagination_file.write_text("# dummy pagination")

    code = "# dummy"
    results = check_code_at_path(code, str(pagination_file))
    dja008_results = [r for r in results if "DJA008" in r[2]]
    assert len(dja008_results) == 1


def test_dja008_violation_views_package_nested_under_app(tmp_path):
    """Should flag views/custom.py nested under another directory when app root exists."""
    # Create: tmp_path/broadcasting/apps.py
    app_root = tmp_path / "broadcasting"
    app_root.mkdir()
    (app_root / "apps.py").write_text("")

    # Create: tmp_path/broadcasting/studio_state/views/custom.py (nested views package)
    nested_dir = app_root / "studio_state"
    nested_dir.mkdir()
    views_pkg = nested_dir / "views"
    views_pkg.mkdir()
    views_file = views_pkg / "custom.py"
    views_file.write_text("# nested views package")

    code = "# dummy"
    results = check_code_at_path(code, str(views_file))
    dja008_results = [r for r in results if "DJA008" in r[2]]
    assert len(dja008_results) == 1


def test_dja008_no_violation_views_at_app_root(tmp_path):
    """Should NOT flag views.py directly in app root (same dir as apps.py)."""
    # Create: tmp_path/broadcasting/apps.py
    app_root = tmp_path / "broadcasting"
    app_root.mkdir()
    (app_root / "apps.py").write_text("")

    # Create: tmp_path/broadcasting/views.py (directly in app root)
    views_file = app_root / "views.py"
    views_file.write_text("# views module")

    code = "# dummy"
    results = check_code_at_path(code, str(views_file))
    dja008_results = [r for r in results if "DJA008" in r[2]]
    assert len(dja008_results) == 0


def test_dja008_no_violation_views_package_at_app_root(tmp_path):
    """Should NOT flag views/custom.py when views is a package directly under app root."""
    # Create: tmp_path/broadcasting/apps.py
    app_root = tmp_path / "broadcasting"
    app_root.mkdir()
    (app_root / "apps.py").write_text("")

    # Create: tmp_path/broadcasting/views/custom.py (views package directly at app root)
    views_pkg = app_root / "views"
    views_pkg.mkdir()
    views_file = views_pkg / "custom.py"
    views_file.write_text("# views package module")

    code = "# dummy"
    results = check_code_at_path(code, str(views_file))
    dja008_results = [r for r in results if "DJA008" in r[2]]
    assert len(dja008_results) == 0


def test_dja008_no_violation_serializers_at_app_root(tmp_path):
    """Should NOT flag serializers.py directly in app root."""
    # Create: tmp_path/accounts/apps.py
    app_root = tmp_path / "accounts"
    app_root.mkdir()
    (app_root / "apps.py").write_text("")

    # Create: tmp_path/accounts/serializers.py
    serializers_file = app_root / "serializers.py"
    serializers_file.write_text("# serializers")

    code = "# dummy"
    results = check_code_at_path(code, str(serializers_file))
    dja008_results = [r for r in results if "DJA008" in r[2]]
    assert len(dja008_results) == 0


def test_dja008_no_violation_serializers_package_at_app_root(tmp_path):
    """Should NOT flag serializers/custom.py when package is at app root."""
    # Create: tmp_path/accounts/apps.py
    app_root = tmp_path / "accounts"
    app_root.mkdir()
    (app_root / "apps.py").write_text("")

    # Create: tmp_path/accounts/serializers/custom.py
    serializers_pkg = app_root / "serializers"
    serializers_pkg.mkdir()
    serializers_file = serializers_pkg / "custom.py"
    serializers_file.write_text("# serializers package")

    code = "# dummy"
    results = check_code_at_path(code, str(serializers_file))
    dja008_results = [r for r in results if "DJA008" in r[2]]
    assert len(dja008_results) == 0


def test_dja008_no_violation_urls_at_app_root(tmp_path):
    """Should NOT flag urls.py directly in app root."""
    # Create: tmp_path/api/apps.py
    app_root = tmp_path / "api"
    app_root.mkdir()
    (app_root / "apps.py").write_text("")

    # Create: tmp_path/api/urls.py
    urls_file = app_root / "urls.py"
    urls_file.write_text("# urls")

    code = "# dummy"
    results = check_code_at_path(code, str(urls_file))
    dja008_results = [r for r in results if "DJA008" in r[2]]
    assert len(dja008_results) == 0


def test_dja008_no_violation_pagination_at_app_root(tmp_path):
    """Should NOT flag pagination.py directly in app root."""
    # Create: tmp_path/core/apps.py
    app_root = tmp_path / "core"
    app_root.mkdir()
    (app_root / "apps.py").write_text("")

    # Create: tmp_path/core/pagination.py
    pagination_file = app_root / "pagination.py"
    pagination_file.write_text("# pagination")

    code = "# dummy"
    results = check_code_at_path(code, str(pagination_file))
    dja008_results = [r for r in results if "DJA008" in r[2]]
    assert len(dja008_results) == 0


def test_dja008_no_violation_no_apps_py_anywhere(tmp_path):
    """Should NOT flag views.py when no apps.py exists in any ancestor (not a Django app)."""
    # Create: tmp_path/core/views.py (no apps.py anywhere in tmp_path tree)
    core_dir = tmp_path / "core"
    core_dir.mkdir()
    views_file = core_dir / "views.py"
    views_file.write_text("# views")

    code = "# dummy"
    results = check_code_at_path(code, str(views_file))
    dja008_results = [r for r in results if "DJA008" in r[2]]
    assert len(dja008_results) == 0


def test_dja008_no_violation_non_convention_file_at_app_root(tmp_path):
    """Should NOT flag models.py (non-convention file) even at app root."""
    # Create: tmp_path/accounts/apps.py
    app_root = tmp_path / "accounts"
    app_root.mkdir()
    (app_root / "apps.py").write_text("")

    # Create: tmp_path/accounts/models.py
    models_file = app_root / "models.py"
    models_file.write_text("# models")

    code = "# dummy"
    results = check_code_at_path(code, str(models_file))
    dja008_results = [r for r in results if "DJA008" in r[2]]
    assert len(dja008_results) == 0


def test_dja008_no_violation_non_convention_file_in_nested_dir(tmp_path):
    """Should NOT flag models.py when nested in random subdirectory."""
    # Create: tmp_path/accounts/apps.py
    app_root = tmp_path / "accounts"
    app_root.mkdir()
    (app_root / "apps.py").write_text("")

    # Create: tmp_path/accounts/utils/models.py (nested but models.py not a convention)
    utils_dir = app_root / "utils"
    utils_dir.mkdir()
    models_file = utils_dir / "models.py"
    models_file.write_text("# models")

    code = "# dummy"
    results = check_code_at_path(code, str(models_file))
    dja008_results = [r for r in results if "DJA008" in r[2]]
    assert len(dja008_results) == 0


def test_dja008_violation_tags_nested_under_app(tmp_path):
    """Should flag tags.py nested under another directory when app root exists elsewhere."""
    # Create: tmp_path/content/apps.py (the app root)
    app_root = tmp_path / "content"
    app_root.mkdir()
    (app_root / "apps.py").write_text("")

    # Create: tmp_path/content/schemas/tags.py (nested, violation)
    nested_dir = app_root / "schemas"
    nested_dir.mkdir()
    tags_file = nested_dir / "tags.py"
    tags_file.write_text("# dummy tags module")

    code = "# dummy"
    results = check_code_at_path(code, str(tags_file))
    dja008_results = [r for r in results if "DJA008" in r[2]]
    assert len(dja008_results) == 1
    assert "DJA008" in dja008_results[0][2]


def test_dja008_no_violation_tags_at_app_root(tmp_path):
    """Should NOT flag tags.py directly in app root."""
    # Create: tmp_path/content/apps.py
    app_root = tmp_path / "content"
    app_root.mkdir()
    (app_root / "apps.py").write_text("")

    # Create: tmp_path/content/tags.py (directly in app root)
    tags_file = app_root / "tags.py"
    tags_file.write_text("# tags module")

    code = "# dummy"
    results = check_code_at_path(code, str(tags_file))
    dja008_results = [r for r in results if "DJA008" in r[2]]
    assert len(dja008_results) == 0


def test_dja008_no_violation_tags_package_at_app_root(tmp_path):
    """Should NOT flag tags/custom.py when tags is a package directly under app root."""
    # Create: tmp_path/content/apps.py
    app_root = tmp_path / "content"
    app_root.mkdir()
    (app_root / "apps.py").write_text("")

    # Create: tmp_path/content/tags/custom.py (tags package directly at app root)
    tags_pkg = app_root / "tags"
    tags_pkg.mkdir()
    tags_file = tags_pkg / "custom.py"
    tags_file.write_text("# tags package module")

    code = "# dummy"
    results = check_code_at_path(code, str(tags_file))
    dja008_results = [r for r in results if "DJA008" in r[2]]
    assert len(dja008_results) == 0


def test_dja008_line_col_is_module_level(tmp_path):
    """DJA008 violation should report line 1, col 0 (module level)."""
    # Create: tmp_path/app/apps.py
    app_root = tmp_path / "app"
    app_root.mkdir()
    (app_root / "apps.py").write_text("")

    # Create: tmp_path/app/nested/views.py
    nested_dir = app_root / "nested"
    nested_dir.mkdir()
    views_file = nested_dir / "views.py"
    views_file.write_text("# dummy")

    code = "# dummy"
    results = check_code_at_path(code, str(views_file))
    dja008_results = [r for r in results if "DJA008" in r[2]]
    assert len(dja008_results) == 1
    line, col, msg, _ = dja008_results[0]
    assert line == 1
    assert col == 0
