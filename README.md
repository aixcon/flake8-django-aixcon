# flake8-django-aixcon

A custom flake8 plugin enforcing Aixcon Django project conventions.

## Installation

```bash
pip install flake8-django-aixcon
```

Or in a uv project:

```bash
uv add --dev flake8-django-aixcon
```

## Rules

| Code       | Description                                                                                                                                     |
|------------|-------------------------------------------------------------------------------------------------------------------------------------------------|
| **DJA001** | Avoid bare `int()`/`float()` cast on request query/data params — use a `serializers.Serializer` instead to prevent 500 errors on invalid input  |
| **DJA002** | Pass `FilterSet` classes through `filterset_to_parameters()` instead of hardcoding them in `@extend_schema(parameters=...)`                     |
| **DJA003** | Use `/me/` endpoint pattern for sensitive user operations instead of exposing user id in URL (e.g., `/me/password/` not `/user/<pk>/password/`) |
| **DJA004** | Custom pagination classes must be defined in `pagination.py` or a `pagination/` package at the app root                                         |
| **DJA005** | APIView/ViewSet classes must be defined in `views.py` or a `views/` package at the app root                                                     |
| **DJA006** | Custom serializer classes must be defined in `serializers.py` or a `serializers/` package at the app root                                       |
| **DJA007** | URL pattern registrations must be defined in `urls.py` or a `urls/` package at the app root                                                     |
| **DJA008** | Convention modules (views, serializers, urls, pagination, tags) must be at Django app root (directory containing `apps.py`)                     |
| **DJA009** | Custom test case classes (`TestCase`, `APITestCase`, etc.) must be defined in `tests.py` or a `tests/` package at the app root                  |
| **DJA010** | Tag constants used in `@extend_schema(tags=...)` (matching `APP_<X>_TAG`) must be defined in `tags.py` or a `tags/` package at the app root    |
| **DJA011** | `@extend_schema(tags=...)`/`@extend_schema_view(tags=...)` must reference an imported constant (e.g., from `tags.py`), not a hardcoded string literal |
| **DJA012** | Tag references in `@extend_schema(tags=...)`/`@extend_schema_view(tags=...)` must be imported from a tags module (`tags.py` or `app.tags`), not from `views.py` or elsewhere |
| **DJA013** | ViewSet action methods must not use `@extend_schema` directly — document actions via `@extend_schema_view` at the class level instead              |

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

## Running the Plugin

```bash
flake8 --select=DJA .
```

Or with all enabled flake8 checks:

```bash
flake8 .
```
