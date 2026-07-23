# pylint-django-aixcon

A custom [pylint](https://pylint.readthedocs.io/) plugin enforcing Aixcon Django project
conventions.

> Migrated from the original `flake8-django-aixcon` plugin. The rule set (DJA001–DJA013)
> is unchanged; the engine is now pylint (astroid-based) instead of flake8, and each rule
> now also has a pylint message id and symbol. The `DJA0NN` code is kept in every message
> text for continuity. DJA014 and DJA015 were added afterwards, directly as pylint checks.

## Installation

```bash
pip install pylint-django-aixcon
```

Or in a uv project:

```bash
uv add --dev pylint-django-aixcon
```

## Usage

Load the plugin and pylint picks up all DJA checks automatically. Configure it once in
`pyproject.toml`:

```toml
[tool.pylint.main]
load-plugins = ["pylint_django_aixcon"]
```

Then run pylint as usual:

```bash
pylint your_app/
```

Or load it ad-hoc from the command line:

```bash
pylint --load-plugins=pylint_django_aixcon your_app/
```

### Running only the DJA checks

Each rule is a normal pylint message, so you can enable/disable it by symbol or by code.
To run *only* the Aixcon Django checks (e.g. when pylint's built-in checks overlap with
ruff), disable everything and re-enable this plugin's messages:

```bash
pylint --load-plugins=pylint_django_aixcon --disable=all \
  --enable=django-bare-request-param-cast,django-filterset-in-parameters,django-sensitive-user-id-in-url,django-pagination-outside-pagination-module,django-view-outside-views-module,django-serializer-outside-serializers-module,django-url-outside-urls-module,django-convention-module-not-at-app-root,django-test-outside-tests-module,django-tag-constant-outside-tags-module,django-schema-tag-string-literal,django-schema-tag-not-from-tags-module,django-viewset-action-extend-schema,django-extend-schema-view,django-response-status-documented \
  your_app/
```

## Rules

All message ids use pylint's plugin-reserved block `99`. The `DJA0NN` code is retained
inside each message text.

| DJA        | pylint id | Symbol                                          | Description                                                                                                                    |
|------------|-----------|-------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------|
| **DJA001** | `W9901`   | `django-bare-request-param-cast`                | Avoid bare `int()`/`float()`/`Decimal()` cast on request query/data params — use a `serializers.Serializer` to prevent 500s   |
| **DJA002** | `C9902`   | `django-filterset-in-parameters`                | Pass `FilterSet` classes through `filterset_to_parameters()` instead of hardcoding them in `@extend_schema(parameters=...)`   |
| **DJA003** | `W9903`   | `django-sensitive-user-id-in-url`               | Use a `/me/` endpoint for sensitive user operations instead of exposing a user id in the URL                                   |
| **DJA004** | `C9904`   | `django-pagination-outside-pagination-module`   | Pagination classes must be defined in `pagination.py` or a `pagination/` package                                              |
| **DJA005** | `C9905`   | `django-view-outside-views-module`              | APIView/ViewSet classes must be defined in `views.py` or a `views/` package                                                   |
| **DJA006** | `C9906`   | `django-serializer-outside-serializers-module`  | Serializer classes must be defined in `serializers.py` or a `serializers/` package                                            |
| **DJA007** | `C9907`   | `django-url-outside-urls-module`                | URL pattern registrations must be defined in `urls.py` or a `urls/` package                                                   |
| **DJA008** | `C9908`   | `django-convention-module-not-at-app-root`      | Convention modules (views, serializers, urls, pagination, tags, tests) must sit at the Django app root (dir with `apps.py`) and must not exist as both a `<name>.py` file and a `<name>/` package |
| **DJA009** | `C9909`   | `django-test-outside-tests-module`              | Test-case classes must be defined in `tests.py` or a `tests/` package                                                         |
| **DJA010** | `C9910`   | `django-tag-constant-outside-tags-module`       | Tag constants matching `APP_<X>_TAG` must be defined in `tags.py` or a `tags/` package                                        |
| **DJA011** | `C9911`   | `django-schema-tag-string-literal`              | `@extend_schema(tags=...)` must reference an imported constant, not a hardcoded string literal                                |
| **DJA012** | `C9912`   | `django-schema-tag-not-from-tags-module`        | Tag references in `@extend_schema(tags=...)` must be imported from a tags module, not from `views.py` or elsewhere            |
| **DJA013** | `C9913`   | `django-viewset-action-extend-schema`           | ViewSet action methods must not use `@extend_schema` directly — document actions via `@extend_schema_view` at the class level |
| **DJA014** | `C9914`   | `django-extend-schema-view`                     | Every `ViewSetMixin` subclass must carry a class-level `@extend_schema_view` (or plain class-level `@extend_schema`, e.g. just for shared `tags=[...]`) decorator |
| **DJA015** | `C9915`   | `django-response-status-documented`             | `return Response(..., status=...)` inside a ViewSet action must have its status code declared in that action's `@extend_schema(responses={...})`                              |

## Examples

### DJA001

**Bad:**

```python
page = int(request.query_params.get("page", 1))  # ValueError on "abc" → 500
```

**Good:**

```python
class QuerySerializer(serializers.Serializer):
    page = serializers.IntegerField(required=False, default=1)

serializer = QuerySerializer(data=request.query_params)
if serializer.is_valid():
    page = serializer.validated_data["page"]
```

### DJA002

**Bad:**

```python
@extend_schema(parameters=[MyFilterSet])
def get(self, request): ...
```

**Good:**

```python
from my_app.utils import filterset_to_parameters

@extend_schema(parameters=filterset_to_parameters(MyFilterSet))
def get(self, request): ...
```

### DJA003

**Bad:**

```python
path("user/<pk>/password/", PasswordChangeView.as_view())
```

**Good:**

```python
path("user/me/password/", PasswordChangeView.as_view())
```

### DJA010

**Bad:**

```python
# views.py
APP_VIDEO_TAG = "영상통화"

@extend_schema(tags=[APP_VIDEO_TAG])
def get(self, request): ...
```

**Good:**

```python
# tags.py
APP_VIDEO_TAG = "영상통화"

# views.py
from .tags import APP_VIDEO_TAG

@extend_schema(tags=[APP_VIDEO_TAG])
def get(self, request): ...
```

### DJA011

**Bad:**

```python
@extend_schema(tags=["영상통화"])
def get(self, request): ...
```

**Good:**

```python
from .tags import APP_VIDEO_TAG

@extend_schema(tags=[APP_VIDEO_TAG])
def get(self, request): ...
```

### DJA012

**Bad:**

```python
# views.py
from broadcasting.views import APP_VIDEO_TAG

@extend_schema(tags=[APP_VIDEO_TAG])
def get(self, request): ...
```

**Good:**

```python
# views.py
from broadcasting.tags import APP_VIDEO_TAG

@extend_schema(tags=[APP_VIDEO_TAG])
def get(self, request): ...
```

### DJA013

**Bad:**

```python
from rest_framework import viewsets
from drf_spectacular.utils import extend_schema

class FooViewSet(viewsets.ModelViewSet):
    queryset = Foo.objects.all()
    serializer_class = FooSerializer

    @extend_schema(summary="Foo 목록 조회")
    def list(self, request):
        return super().list(request)

    @extend_schema(summary="Foo 생성")
    def create(self, request):
        return super().create(request)
```

**Good:**

```python
from rest_framework import viewsets
from drf_spectacular.utils import extend_schema, extend_schema_view

@extend_schema_view(
    list=extend_schema(summary="Foo 목록 조회", tags=["Foo"]),
    retrieve=extend_schema(summary="Foo 상세 조회", tags=["Foo"]),
    create=extend_schema(summary="Foo 생성", tags=["Foo"]),
    update=extend_schema(summary="Foo 수정", tags=["Foo"]),
    partial_update=extend_schema(summary="Foo 부분 수정", tags=["Foo"]),
    destroy=extend_schema(summary="Foo 삭제", tags=["Foo"]),
)
class FooViewSet(viewsets.ModelViewSet):
    queryset = Foo.objects.all()
    serializer_class = FooSerializer
```

### DJA014

**Bad:**

```python
from rest_framework import viewsets

class FooViewSet(viewsets.ModelViewSet):
    queryset = Foo.objects.all()
    serializer_class = FooSerializer
```

**Good:**

```python
from rest_framework import viewsets
from drf_spectacular.utils import extend_schema, extend_schema_view

@extend_schema_view(
    list=extend_schema(summary="Foo 목록 조회", tags=["Foo"]),
    retrieve=extend_schema(summary="Foo 상세 조회", tags=["Foo"]),
)
class FooViewSet(viewsets.ModelViewSet):
    queryset = Foo.objects.all()
    serializer_class = FooSerializer
```

A plain class-level `@extend_schema(...)` also satisfies the rule, for viewsets that
only need shared tags rather than per-action documentation:

```python
@extend_schema(tags=["Foo"])
class FooViewSet(viewsets.ModelViewSet):
    queryset = Foo.objects.all()
    serializer_class = FooSerializer
```

### DJA015

**Bad:**

```python
@extend_schema_view(
    list=extend_schema(responses={200: FooSerializer}),
)
class FooViewSet(viewsets.ModelViewSet):
    def list(self, request):
        try:
            return super().list(request)
        except ValueError as e:
            # 400 is never mentioned in `responses={...}` above.
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
```

**Good:**

```python
@extend_schema_view(
    list=extend_schema(
        responses={
            200: FooSerializer,
            400: OpenApiResponse(description="Invalid parameters"),
        },
    ),
)
class FooViewSet(viewsets.ModelViewSet):
    def list(self, request):
        try:
            return super().list(request)
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
```

A shared class-level `@extend_schema(responses={...})` (see DJA014) documents every
action's returns at once, and an action missing from `@extend_schema_view(...)` entirely
is left to DJA014 rather than flagged here.

## Development

```bash
uv sync
uv run pytest
```

Each rule is its own `BaseChecker` subclass in `pylint_django_aixcon/checker/`, registered
one-by-one in `pylint_django_aixcon/__init__.py`. Tests drive the checkers through pylint's
`ASTWalker` + `UnittestLinter` (see `tests/utils.py`).
