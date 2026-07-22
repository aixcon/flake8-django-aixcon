"""flake8-django-aixcon - Aixcon Django project-specific flake8 plugin"""

__version__ = "0.1.0"
__author__ = "Aixcon Dev Team"

from flake8_django_aixcon.checks import DjangoAixconChecker

__all__ = ["DjangoAixconChecker"]
