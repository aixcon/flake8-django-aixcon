"""DJA003: sensitive user action exposes a user id in the URL instead of ``/me/``."""

from __future__ import annotations

import re

from astroid import nodes

from ._base import AixconChecker, attr_or_name

_PK_CONVERTER = re.compile(r"<(?:[a-zA-Z_]+:)?(?:pk|user_id|id)>")
_SENSITIVE_KEYWORDS = ("password", "email", "profile")


class DjangoSensitiveUserIdInUrlChecker(AixconChecker):
    name = "django-sensitive-user-id-in-url"
    msgs = {
        "W9903": (
            "DJA003 sensitive user action should use /me/ endpoint with request.user "
            "instead of exposing user id in the URL",
            name,
            "URL patterns for sensitive user operations (password/email/profile) should "
            "resolve the account from request.user via a /me/ endpoint rather than a "
            "<pk>/<id>/<user_id> converter.",
        ),
    }

    def visit_call(self, node: nodes.Call) -> None:
        if attr_or_name(node.func) not in ("path", "re_path"):
            return
        if not node.args:
            return
        pattern_node = node.args[0]
        if isinstance(pattern_node, nodes.Const) and isinstance(pattern_node.value, str):
            pattern = pattern_node.value
            if _PK_CONVERTER.search(pattern) and self._contains_sensitive_keyword(pattern):
                self.add_message(self.name, node=node)

    def _contains_sensitive_keyword(self, pattern: str) -> bool:
        lowered = pattern.lower()
        return any(keyword in lowered for keyword in _SENSITIVE_KEYWORDS)
