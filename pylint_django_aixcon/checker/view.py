"""DJA014: ViewSetMixin subclasses must be documented via ``@extend_schema_view``
(or a plain class-level ``@extend_schema``).

DJA015: ``return Response(..., status=...)`` inside a ViewSet action must have its
status code declared in that action's ``@extend_schema(responses={...})``.
"""

from __future__ import annotations

import re

from astroid import nodes
from astroid.bases import Proxy
from astroid.typing import InferenceResult

from pylint_django_aixcon.checker._base import AixconChecker, attr_or_name

_STATUS_CODE_RE = re.compile(r"^HTTP_(\d{3})_")

_VIEWSET_BASES = frozenset({
    "ViewSet",
    "GenericViewSet",
    "ReadOnlyModelViewSet",
    "ModelViewSet",
})

class DjangoBaseViewSetChecker(AixconChecker):
    def _is_viewset_mixin(self, node: nodes.ClassDef | Proxy) -> bool:
        """True if the given class is a subclass of a known DRF ViewSet base."""
        return any(attr_or_name(base) in _VIEWSET_BASES for base in node.bases)

    def _has_schema_decorator(self, node: nodes.ClassDef) -> bool:
        """True if the class carries a class-level @extend_schema_view or @extend_schema."""
        if node.decorators is None:
            return False

        return any(
            isinstance(decorator, nodes.Call)
            and attr_or_name(decorator.func) in ("extend_schema_view", "extend_schema")
            for decorator in node.decorators.nodes
        )


class DjangoViewChecker(DjangoBaseViewSetChecker):
    name = "django-extend-schema-view"
    msgs = {
        "C9914": (
            "DJA014 ViewSetMixin subclass should use @extend_schema_view (or a "
            "class-level @extend_schema) decorator to document its actions, instead of "
            "leaving them undocumented or documenting them inline",
            name,
            "Every ViewSetMixin subclass (ViewSet/GenericViewSet/ModelViewSet/...) should "
            "carry a class-level @extend_schema_view (or plain class-level @extend_schema, "
            "e.g. just to set shared tags=[...]) decorator so its actions are documented "
            "in one place.",
        ),
    }

    def visit_classdef(self, node: nodes.ClassDef) -> None:
        if not self._is_viewset_mixin(node):
            return

        if not self._has_schema_decorator(node):
            self.add_message(self.name, node=node)


class DjangoResponseChecker(DjangoBaseViewSetChecker):
    name = "django-response-status-documented"
    msgs = {
        "C9915": (
            "DJA015 return Response(..., status=...) uses a status code that is not "
            "declared in this action's @extend_schema(responses={...})",
            name,
            "Every `return Response(..., status=...)` inside a ViewSet action should have "
            "its status code listed in that action's `responses={...}` mapping, declared "
            "via @extend_schema_view at the class level (or a shared class-level "
            "@extend_schema(responses={...})), so the OpenAPI schema documents every "
            "response the endpoint can actually produce.",
        ),
    }

    def visit_classdef(self, node: nodes.ClassDef) -> None:
        if not self._is_viewset_mixin(node):
            return

        shared_codes = self._own_extend_schema_responses(node)
        per_action_codes = self._extend_schema_view_responses(node)

        for item in node.body:
            if not isinstance(item, (nodes.FunctionDef, nodes.AsyncFunctionDef)):
                continue
            documented = per_action_codes.get(item.name)
            if documented is None:
                documented = self._own_extend_schema_responses(item)
            if documented is None:
                documented = shared_codes
            if documented is None:
                continue
            self._check_method(item, documented)

    def _check_method(
        self, node: nodes.FunctionDef | nodes.AsyncFunctionDef, documented: set[str]
    ) -> None:
        for ret in node.nodes_of_class(nodes.Return):
            if not (
                isinstance(ret.value, nodes.Call) and attr_or_name(ret.value.func) == "Response"
            ):
                continue
            code = self._response_status_code(ret.value)
            if code is not None and code not in documented:
                self.add_message(self.name, node=ret)

    def _response_status_code(self, call: nodes.Call) -> str | None:
        for keyword in call.keywords or []:
            if keyword.arg == "status":
                return self._extract_code(keyword.value)
        return None

    def _extend_schema_view_responses(self, node: nodes.ClassDef) -> dict[str, set[str]]:
        """Map action name -> documented status codes from @extend_schema_view(...)."""
        result: dict[str, set[str]] = {}
        if node.decorators is None:
            return result

        for decorator in node.decorators.nodes:
            if not (
                isinstance(decorator, nodes.Call)
                and attr_or_name(decorator.func) == "extend_schema_view"
            ):
                continue
            for keyword in decorator.keywords or []:
                if (
                    keyword.arg is not None
                    and isinstance(keyword.value, nodes.Call)
                    and attr_or_name(keyword.value.func) == "extend_schema"
                ):
                    result[keyword.arg] = self._responses_codes(keyword.value)
        return result

    def _own_extend_schema_responses(
        self, node: nodes.ClassDef | nodes.FunctionDef | nodes.AsyncFunctionDef
    ) -> set[str] | None:
        """Status codes from a class/method-level ``@extend_schema(responses={...})``."""
        if node.decorators is None:
            return None
        for decorator in node.decorators.nodes:
            if (
                isinstance(decorator, nodes.Call)
                and attr_or_name(decorator.func) == "extend_schema"
            ):
                return self._responses_codes(decorator)
        return None

    def _responses_codes(self, extend_schema_call: nodes.Call) -> set[str]:
        """Status codes declared in an @extend_schema(...) call's ``responses=`` kwarg."""
        for keyword in extend_schema_call.keywords or []:
            if keyword.arg == "responses" and isinstance(keyword.value, nodes.Dict):
                codes = set()
                for key, _ in keyword.value.items:
                    code = self._extract_code(key)
                    if code is not None:
                        codes.add(code)
                return codes
        return set()

    def _extract_code(self, node: InferenceResult) -> str | None:
        """Canonicalize a status code node (``400`` or ``status.HTTP_400_BAD_REQUEST``)
        down to its numeric string, so both spellings can be compared directly."""
        if (
            isinstance(node, nodes.Const)
            and isinstance(node.value, int)
            and not isinstance(node.value, bool)
        ):
            return str(node.value)
        if isinstance(node, nodes.Attribute):
            match = _STATUS_CODE_RE.match(node.attrname)
            if match:
                return match.group(1)
        return None
