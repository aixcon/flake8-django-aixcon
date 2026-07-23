import ast

from flake8_django_aixcon import DjangoAixconChecker


def check_code(code_str, filename="test.py"):
    """Parse code and run the checker with custom filename."""
    tree = ast.parse(code_str)
    checker = DjangoAixconChecker(tree=tree, filename=filename)
    return list(checker.run())


def check_code_at_path(code_str, filepath):
    """Parse code and run the checker with real filepath."""
    tree = ast.parse(code_str)
    checker = DjangoAixconChecker(tree=tree, filename=filepath)
    return list(checker.run())
