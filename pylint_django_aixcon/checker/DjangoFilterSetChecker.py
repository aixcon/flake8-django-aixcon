from astroid import nodes
from astroid.exceptions import InferenceError

from pylint_django_aixcon.checker._base import AixconChecker


class DjangoFilterSetChecker(AixconChecker):
    name = "django-filterset"
    msgs = {
        "W9001": (
            "FilterSet field does not exist in Meta.model or is not defined as a filter method",
            "django-filterset",
            "FilterSet should have fields that exist in Meta.model or are defined as "
            "filter methods",
        ),
    }

    def visit_classdef(self, node: nodes.ClassDef) -> None:
        if not (self._is_filterset(node) and self._has_meta_class(node)):
            return
        meta_node: nodes.ClassDef | None = None
        for child in node.body:
            if isinstance(child, nodes.ClassDef) and child.name == "Meta":
                meta_node = child
                break
        if meta_node is None:
            return
        model = self._get_model_class(meta_node)
        model_fields = self._get_model_field_names(model) if model is not None else set()
        method_names = self._get_method_names(node)

        for field_name, field_node in self._get_meta_fields(meta_node):
            declared_filter = self._find_declared_filter(node, field_name)
            method_kwarg = (
                self._get_method_kwarg(declared_filter) if declared_filter is not None else None
            )
            if method_kwarg is not None:
                if method_kwarg not in method_names:
                    self.add_message(self.name, node=field_node)
                continue

            target_field = field_name
            if declared_filter is not None:
                field_name_kwarg = self._get_field_name_kwarg(declared_filter)
                if field_name_kwarg is not None:
                    target_field = field_name_kwarg

            if self._resolves_to_model_field(target_field, model_fields):
                continue
            if f"filter_{field_name}" in method_names:
                continue
            self.add_message(self.name, node=field_node)

    def _get_meta_fields(self, meta_node: nodes.ClassDef) -> list[tuple[str, nodes.Const]]:
        for child in meta_node.body:
            if not isinstance(child, nodes.Assign):
                continue
            if not any(
                isinstance(target, nodes.AssignName) and target.name == "fields"
                for target in child.targets
            ):
                continue
            if not isinstance(child.value, (nodes.List, nodes.Tuple)):
                return []
            fields: list[tuple[str, nodes.Const]] = []
            for elt in child.value.elts:
                if isinstance(elt, nodes.Const) and isinstance(elt.value, str):
                    fields.append((elt.value, elt))
            return fields
        return []

    def _get_method_names(self, node: nodes.ClassDef) -> set[str]:
        return {child.name for child in node.body if isinstance(child, nodes.FunctionDef)}

    def _find_declared_filter(self, node: nodes.ClassDef, field_name: str) -> nodes.Call | None:
        """Return the ``Filter(...)`` call assigned to ``field_name`` at class level, if any."""
        for child in node.body:
            if not isinstance(child, nodes.Assign):
                continue
            if not any(
                isinstance(target, nodes.AssignName) and target.name == field_name
                for target in child.targets
            ):
                continue
            return child.value if isinstance(child.value, nodes.Call) else None
        return None

    def _get_method_kwarg(self, call_node: nodes.Call) -> str | None:
        for keyword in call_node.keywords or []:
            if (
                keyword.arg == "method"
                and isinstance(keyword.value, nodes.Const)
                and isinstance(keyword.value.value, str)
            ):
                return keyword.value.value
        return None

    def _get_field_name_kwarg(self, call_node: nodes.Call) -> str | None:
        for keyword in call_node.keywords or []:
            if (
                keyword.arg == "field_name"
                and isinstance(keyword.value, nodes.Const)
                and isinstance(keyword.value.value, str)
            ):
                return keyword.value.value
        return None

    def _resolves_to_model_field(self, field_name: str, model_fields: set[str]) -> bool:
        """Match ``field_name`` against the model's declared fields, accounting for
        a ``related__lookup`` relation traversal (only the leading segment needs to
        be a real field) and a foreign key's ``<field>_id`` attname (Django exposes
        this accessor even though the model only declares ``<field>``)."""
        head = field_name.split("__", 1)[0]
        if head in model_fields:
            return True
        if head.endswith("_id") and head[: -len("_id")] in model_fields:
            return True
        return False

    def _get_model_class(self, meta_node: nodes.ClassDef) -> nodes.ClassDef | None:
        for child in meta_node.body:
            if not isinstance(child, nodes.Assign):
                continue
            if not any(
                isinstance(target, nodes.AssignName) and target.name == "model"
                for target in child.targets
            ):
                continue
            try:
                inferred = next(child.value.infer())
            except (InferenceError, StopIteration):
                return None
            return inferred if isinstance(inferred, nodes.ClassDef) else None
        return None

    def _get_model_field_names(self, model_node: nodes.ClassDef) -> set[str]:
        field_names: set[str] = set()
        for klass in (model_node, *model_node.ancestors()):
            for child in klass.body:
                if isinstance(child, nodes.Assign):
                    field_names.update(
                        target.name
                        for target in child.targets
                        if isinstance(target, nodes.AssignName)
                    )
                elif isinstance(child, nodes.AnnAssign) and isinstance(
                    child.target, nodes.AssignName
                ):
                    field_names.add(child.target.name)
        return field_names

    def _is_filterset(self, node: nodes.ClassDef) -> bool:
        for base in node.bases:
            try:
                inferred = base.inferred()
            except InferenceError:
                continue
            for ancestor in inferred:
                if not isinstance(ancestor, nodes.ClassDef):
                    continue
                if any(
                    "BaseFilterSet" in klass.qname() for klass in (ancestor, *ancestor.ancestors())
                ):
                    return True
        return False

    def _has_meta_class(self, node: nodes.ClassDef) -> bool:
        return any(
            isinstance(child, nodes.ClassDef) and child.name == "Meta" for child in node.body
        )
