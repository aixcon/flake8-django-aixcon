"""Tests for DJA008: convention modules must sit at the Django app root."""

from .utils import lint_code, messages_for


def test_dja008_violation_views_nested_under_app(tmp_path):
    """Should flag views.py nested under another directory when app root exists elsewhere."""
    app_root = tmp_path / "broadcasting"
    app_root.mkdir()
    (app_root / "apps.py").write_text("")

    nested_dir = app_root / "studio_state"
    nested_dir.mkdir()
    views_file = nested_dir / "views.py"
    views_file.write_text("# dummy code")

    results = lint_code("# dummy view module", filename=str(views_file))
    assert len(messages_for(results, "DJA008")) == 1


def test_dja008_violation_serializers_nested_under_app(tmp_path):
    """Should flag serializers.py nested under another directory when app root exists."""
    app_root = tmp_path / "healthcare"
    app_root.mkdir()
    (app_root / "apps.py").write_text("")

    nested_dir = app_root / "external"
    nested_dir.mkdir()
    serializers_file = nested_dir / "serializers.py"
    serializers_file.write_text("# dummy serializer module")

    results = lint_code("# dummy", filename=str(serializers_file))
    assert len(messages_for(results, "DJA008")) == 1


def test_dja008_violation_urls_nested_under_app(tmp_path):
    """Should flag urls.py nested under another directory when app root exists."""
    app_root = tmp_path / "lifecare"
    app_root.mkdir()
    (app_root / "apps.py").write_text("")

    nested_dir = app_root / "external"
    nested_dir.mkdir()
    urls_file = nested_dir / "urls.py"
    urls_file.write_text("# dummy urls")

    results = lint_code("# dummy", filename=str(urls_file))
    assert len(messages_for(results, "DJA008")) == 1


def test_dja008_violation_pagination_nested_under_app(tmp_path):
    """Should flag pagination.py nested under another directory when app root exists."""
    app_root = tmp_path / "promo"
    app_root.mkdir()
    (app_root / "apps.py").write_text("")

    nested_dir = app_root / "external"
    nested_dir.mkdir()
    pagination_file = nested_dir / "pagination.py"
    pagination_file.write_text("# dummy pagination")

    results = lint_code("# dummy", filename=str(pagination_file))
    assert len(messages_for(results, "DJA008")) == 1


def test_dja008_violation_views_package_nested_under_app(tmp_path):
    """Should flag views/custom.py nested under another directory when app root exists."""
    app_root = tmp_path / "broadcasting"
    app_root.mkdir()
    (app_root / "apps.py").write_text("")

    nested_dir = app_root / "studio_state"
    nested_dir.mkdir()
    views_pkg = nested_dir / "views"
    views_pkg.mkdir()
    views_file = views_pkg / "custom.py"
    views_file.write_text("# nested views package")

    results = lint_code("# dummy", filename=str(views_file))
    assert len(messages_for(results, "DJA008")) == 1


def test_dja008_no_violation_views_at_app_root(tmp_path):
    """Should NOT flag views.py directly in app root (same dir as apps.py)."""
    app_root = tmp_path / "broadcasting"
    app_root.mkdir()
    (app_root / "apps.py").write_text("")

    views_file = app_root / "views.py"
    views_file.write_text("# views module")

    results = lint_code("# dummy", filename=str(views_file))
    assert len(messages_for(results, "DJA008")) == 0


def test_dja008_no_violation_views_package_at_app_root(tmp_path):
    """Should NOT flag views/custom.py when views is a package directly under app root."""
    app_root = tmp_path / "broadcasting"
    app_root.mkdir()
    (app_root / "apps.py").write_text("")

    views_pkg = app_root / "views"
    views_pkg.mkdir()
    views_file = views_pkg / "custom.py"
    views_file.write_text("# views package module")

    results = lint_code("# dummy", filename=str(views_file))
    assert len(messages_for(results, "DJA008")) == 0


def test_dja008_no_violation_serializers_at_app_root(tmp_path):
    """Should NOT flag serializers.py directly in app root."""
    app_root = tmp_path / "accounts"
    app_root.mkdir()
    (app_root / "apps.py").write_text("")

    serializers_file = app_root / "serializers.py"
    serializers_file.write_text("# serializers")

    results = lint_code("# dummy", filename=str(serializers_file))
    assert len(messages_for(results, "DJA008")) == 0


def test_dja008_no_violation_serializers_package_at_app_root(tmp_path):
    """Should NOT flag serializers/custom.py when package is at app root."""
    app_root = tmp_path / "accounts"
    app_root.mkdir()
    (app_root / "apps.py").write_text("")

    serializers_pkg = app_root / "serializers"
    serializers_pkg.mkdir()
    serializers_file = serializers_pkg / "custom.py"
    serializers_file.write_text("# serializers package")

    results = lint_code("# dummy", filename=str(serializers_file))
    assert len(messages_for(results, "DJA008")) == 0


def test_dja008_no_violation_urls_at_app_root(tmp_path):
    """Should NOT flag urls.py directly in app root."""
    app_root = tmp_path / "api"
    app_root.mkdir()
    (app_root / "apps.py").write_text("")

    urls_file = app_root / "urls.py"
    urls_file.write_text("# urls")

    results = lint_code("# dummy", filename=str(urls_file))
    assert len(messages_for(results, "DJA008")) == 0


def test_dja008_no_violation_pagination_at_app_root(tmp_path):
    """Should NOT flag pagination.py directly in app root."""
    app_root = tmp_path / "core"
    app_root.mkdir()
    (app_root / "apps.py").write_text("")

    pagination_file = app_root / "pagination.py"
    pagination_file.write_text("# pagination")

    results = lint_code("# dummy", filename=str(pagination_file))
    assert len(messages_for(results, "DJA008")) == 0


def test_dja008_no_violation_no_apps_py_anywhere(tmp_path):
    """Should NOT flag views.py when no apps.py exists in any ancestor (not a Django app)."""
    core_dir = tmp_path / "core"
    core_dir.mkdir()
    views_file = core_dir / "views.py"
    views_file.write_text("# views")

    results = lint_code("# dummy", filename=str(views_file))
    assert len(messages_for(results, "DJA008")) == 0


def test_dja008_no_violation_non_convention_file_at_app_root(tmp_path):
    """Should NOT flag models.py (non-convention file) even at app root."""
    app_root = tmp_path / "accounts"
    app_root.mkdir()
    (app_root / "apps.py").write_text("")

    models_file = app_root / "models.py"
    models_file.write_text("# models")

    results = lint_code("# dummy", filename=str(models_file))
    assert len(messages_for(results, "DJA008")) == 0


def test_dja008_no_violation_non_convention_file_in_nested_dir(tmp_path):
    """Should NOT flag models.py when nested in random subdirectory."""
    app_root = tmp_path / "accounts"
    app_root.mkdir()
    (app_root / "apps.py").write_text("")

    utils_dir = app_root / "utils"
    utils_dir.mkdir()
    models_file = utils_dir / "models.py"
    models_file.write_text("# models")

    results = lint_code("# dummy", filename=str(models_file))
    assert len(messages_for(results, "DJA008")) == 0


def test_dja008_violation_tags_nested_under_app(tmp_path):
    """Should flag tags.py nested under another directory when app root exists elsewhere."""
    app_root = tmp_path / "content"
    app_root.mkdir()
    (app_root / "apps.py").write_text("")

    nested_dir = app_root / "schemas"
    nested_dir.mkdir()
    tags_file = nested_dir / "tags.py"
    tags_file.write_text("# dummy tags module")

    results = lint_code("# dummy", filename=str(tags_file))
    assert len(messages_for(results, "DJA008")) == 1


def test_dja008_no_violation_tags_at_app_root(tmp_path):
    """Should NOT flag tags.py directly in app root."""
    app_root = tmp_path / "content"
    app_root.mkdir()
    (app_root / "apps.py").write_text("")

    tags_file = app_root / "tags.py"
    tags_file.write_text("# tags module")

    results = lint_code("# dummy", filename=str(tags_file))
    assert len(messages_for(results, "DJA008")) == 0


def test_dja008_no_violation_tags_package_at_app_root(tmp_path):
    """Should NOT flag tags/custom.py when tags is a package directly under app root."""
    app_root = tmp_path / "content"
    app_root.mkdir()
    (app_root / "apps.py").write_text("")

    tags_pkg = app_root / "tags"
    tags_pkg.mkdir()
    tags_file = tags_pkg / "custom.py"
    tags_file.write_text("# tags package module")

    results = lint_code("# dummy", filename=str(tags_file))
    assert len(messages_for(results, "DJA008")) == 0


def test_dja008_violation_views_file_and_package_both_exist(tmp_path):
    """Should flag views.py when a views/ package also exists for the same app."""
    app_root = tmp_path / "broadcasting"
    app_root.mkdir()
    (app_root / "apps.py").write_text("")

    views_file = app_root / "views.py"
    views_file.write_text("# stray flat views module")

    views_pkg = app_root / "views"
    views_pkg.mkdir()
    (views_pkg / "__init__.py").write_text("")

    results = lint_code("# dummy", filename=str(views_file))
    assert len(messages_for(results, "DJA008")) == 1


def test_dja008_no_violation_views_package_file_not_flagged_when_duplicate(tmp_path):
    """Should NOT flag files inside views/ when a duplicate views.py also exists (package wins)."""
    app_root = tmp_path / "broadcasting"
    app_root.mkdir()
    (app_root / "apps.py").write_text("")

    (app_root / "views.py").write_text("# stray flat views module")

    views_pkg = app_root / "views"
    views_pkg.mkdir()
    (views_pkg / "__init__.py").write_text("")
    custom_file = views_pkg / "custom.py"
    custom_file.write_text("# views package module")

    results = lint_code("# dummy", filename=str(custom_file))
    assert len(messages_for(results, "DJA008")) == 0


def test_dja008_no_violation_views_dir_without_init_is_not_duplicate(tmp_path):
    """Should NOT flag views.py when a same-named dir exists but isn't a real package."""
    app_root = tmp_path / "broadcasting"
    app_root.mkdir()
    (app_root / "apps.py").write_text("")

    views_file = app_root / "views.py"
    views_file.write_text("# views module")

    not_a_package = app_root / "views"
    not_a_package.mkdir()
    (not_a_package / "notes.txt").write_text("just some notes")

    results = lint_code("# dummy", filename=str(views_file))
    assert len(messages_for(results, "DJA008")) == 0


def test_dja008_violation_serializers_file_and_package_both_exist(tmp_path):
    """Should flag serializers.py when a serializers/ package also exists for the same app."""
    app_root = tmp_path / "healthcare"
    app_root.mkdir()
    (app_root / "apps.py").write_text("")

    serializers_file = app_root / "serializers.py"
    serializers_file.write_text("# stray flat serializers module")

    serializers_pkg = app_root / "serializers"
    serializers_pkg.mkdir()
    (serializers_pkg / "__init__.py").write_text("")

    results = lint_code("# dummy", filename=str(serializers_file))
    assert len(messages_for(results, "DJA008")) == 1


def test_dja008_line_col_is_module_level(tmp_path):
    """DJA008 violation should report line 1, col 0 (top of module)."""
    app_root = tmp_path / "app"
    app_root.mkdir()
    (app_root / "apps.py").write_text("")

    nested_dir = app_root / "nested"
    nested_dir.mkdir()
    views_file = nested_dir / "views.py"
    views_file.write_text("# dummy")

    results = messages_for(lint_code("# dummy", filename=str(views_file)), "DJA008")
    assert len(results) == 1
    assert results[0].line == 1
    assert results[0].col_offset == 0
