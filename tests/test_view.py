import astroid
from astroid import nodes
from pylint.testutils import CheckerTestCase, MessageTest

from pylint_django_aixcon import DjangoResponseChecker


class TestDjangoResponseChecker(CheckerTestCase):
    CHECKER_CLASS = DjangoResponseChecker

    def test_no_message_when_status_is_documented(self):
        node = astroid.extract_node(
            """
            from rest_framework import status
            from rest_framework.response import Response
            from rest_framework.viewsets import ModelViewSet
            from drf_spectacular.utils import extend_schema, extend_schema_view

            @extend_schema_view(
                list=extend_schema(responses={200: None, 404: None}),
            )
            class MyViewSet(ModelViewSet): #@
                queryset = None
                serializer_class = None

                def list(self, request):
                    return Response({"error": "not found"}, status=status.HTTP_404_NOT_FOUND)
            """
        )
        assert isinstance(node, nodes.ClassDef)
        with self.assertNoMessages():
            self.checker.visit_classdef(node)

    def test_adds_message_for_undocumented_status(self):
        node = astroid.extract_node(
            """
            from rest_framework import status
            from rest_framework.response import Response
            from rest_framework.viewsets import ModelViewSet
            from drf_spectacular.utils import extend_schema, extend_schema_view

            @extend_schema_view(
                list=extend_schema(responses={200: None}),
            )
            class MyViewSet(ModelViewSet): #@
                queryset = None
                serializer_class = None

                def list(self, request):
                    return Response(
                        {"error": "boom"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR
                    )
            """
        )
        assert isinstance(node, nodes.ClassDef)
        list_method = node.body[-1]
        assert isinstance(list_method, nodes.FunctionDef)
        return_node = list_method.body[0]

        with self.assertAddsMessages(
            MessageTest(msg_id=self.checker.name, node=return_node),
            ignore_position=True,
        ):
            self.checker.visit_classdef(node)
