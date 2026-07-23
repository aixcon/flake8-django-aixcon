from astroid import nodes

from pylint_django_aixcon.checker._base import AixconChecker


class DjangoViewChecker(AixconChecker):
    name = 'django-extend-schema-view'
    msgs = {
        'C9001': (
            'ViewSetMixin subclass should use @extend_schema_view decorator',
            name,
            'django-viewset-mixin-extend-schema-view',
        ),
    }

    # find ancestor is ViewSetMixin
    def visit_classdef(self, node: nodes.ClassDef) -> None:
        if self._is_viewset_mixin(node):
            self.add_message(
                "C9001",
                node=node,
                line=node.lineno,
                col_offset=node.col_offset,
                args=f"ViewSetMixin subclass '{node.name}' should use @extend_schema_view decorator",
            )
    def _is_viewset_mixin(self, node: nodes.ClassDef) -> bool:
        """True if the given class is a subclass of ViewSetMixin."""
        return any(
            ancestor.name == 'ViewSetMixin'
            for ancestor in node.ancestors()
        )

