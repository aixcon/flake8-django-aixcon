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
