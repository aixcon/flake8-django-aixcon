from astroid import nodes
from astroid.exceptions import InferenceError

from pylint_django_aixcon.checker._base import AixconChecker


class DjangoFilterSetChecker(AixconChecker):
    name = "django-filterset"
    msgs = {
        "W9001": (
            "FilterSet field does not exist in Meta.model or is not defined as a filter method",
            "django-filterset",
            "FilterSet should have fields that exist in Meta.model or are defined as filter methods",
        ),
    }

    def visit_classdef(self, node: nodes.ClassDef) -> None:
        if self._is_filterset(node) and self._has_meta_class(node):
            if self.linter.verbose:
                for child in node.body:
                    if isinstance(child, nodes.ClassDef) and child.name == "Meta":
                        print(child.repr_tree())
                        model = self._get_model_class(child)
                        if model is not None:
                            print(model.repr_tree())
                            print(self._get_model_field_names(model))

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
