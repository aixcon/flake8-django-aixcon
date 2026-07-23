"""Integration tests: the plugin registers cleanly with a real PyLinter."""

from pylint.lint import PyLinter

from pylint_django_aixcon import register
from pylint_django_aixcon.checker import DjangoAixconChecker
from tests.utils import SYMBOL

# Expected (DJA code, numeric message id, symbol) for all 13 rules.
EXPECTED = {
    "DJA001": "W9901",
    "DJA002": "C9902",
    "DJA003": "W9903",
    "DJA004": "C9904",
    "DJA005": "C9905",
    "DJA006": "C9906",
    "DJA007": "C9907",
    "DJA008": "C9908",
    "DJA009": "C9909",
    "DJA010": "C9910",
    "DJA011": "C9911",
    "DJA012": "C9912",
    "DJA013": "C9913",
}


def test_register_adds_checker():
    """register() should add exactly the DjangoAixconChecker."""
    linter = PyLinter()
    before = {type(c) for c in linter.get_checkers()}
    register(linter)
    after = {type(c) for c in linter.get_checkers()}
    assert DjangoAixconChecker in after - before


def test_all_messages_registered_with_expected_ids_and_symbols():
    """All 13 messages register with the expected numeric id + symbol (no collisions)."""
    linter = PyLinter()
    register(linter)
    store = linter.msgs_store
    for dja_code, msg_id in EXPECTED.items():
        definitions = store.get_message_definitions(msg_id)
        assert len(definitions) == 1, f"{msg_id} should resolve to exactly one message"
        assert definitions[0].symbol == SYMBOL[dja_code]


def test_message_templates_keep_the_dja_code():
    """Each rendered message keeps its DJA0NN token for continuity with flake8 output."""
    checker_msgs = DjangoAixconChecker.msgs
    for dja_code, msg_id in EXPECTED.items():
        template = checker_msgs[msg_id][0]
        assert dja_code in template, f"{msg_id} template should mention {dja_code}"


def test_thirteen_messages_defined():
    """The checker should define exactly 13 messages (DJA001–DJA013)."""
    assert len(DjangoAixconChecker.msgs) == 13
