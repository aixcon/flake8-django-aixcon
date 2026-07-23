"""Integration tests: the plugin registers cleanly with a real PyLinter."""

from pylint.lint import PyLinter

from pylint_django_aixcon import register
from pylint_django_aixcon.checker import CHECKERS
from tests.utils import SYMBOL

# The full msgs catalog across every per-rule checker (each owns exactly one message).
ALL_MSGS = {msg_id: msg for checker in CHECKERS for msg_id, msg in checker.msgs.items()}

# Expected (DJA code, numeric message id, symbol) for all 15 rules.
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
    "DJA014": "C9914",
    "DJA015": "C9915",
}


def test_register_adds_every_rule_checker():
    """register() should add exactly one checker per rule (DJA001–DJA015)."""
    linter = PyLinter()
    before = {type(c) for c in linter.get_checkers()}
    register(linter)
    added = {type(c) for c in linter.get_checkers()} - before
    assert added == set(CHECKERS)


def test_all_messages_registered_with_expected_ids_and_symbols():
    """All 15 messages register with the expected numeric id + symbol (no collisions)."""
    linter = PyLinter()
    register(linter)
    store = linter.msgs_store
    for dja_code, msg_id in EXPECTED.items():
        definitions = store.get_message_definitions(msg_id)
        assert len(definitions) == 1, f"{msg_id} should resolve to exactly one message"
        assert definitions[0].symbol == SYMBOL[dja_code]


def test_message_templates_keep_the_dja_code():
    """Each rendered message keeps its DJA0NN token for continuity with flake8 output."""
    for dja_code, msg_id in EXPECTED.items():
        template = ALL_MSGS[msg_id][0]
        assert dja_code in template, f"{msg_id} template should mention {dja_code}"


def test_sixteen_checkers_each_defining_one_message():
    """There should be 16 per-rule checkers: 13 legacy DJA001-DJA013 rules, the
    pylint-native DjangoFilterSetChecker (W9001), and DJA014/DJA015, defining 16
    messages total."""
    assert len(CHECKERS) == 16
    assert all(len(checker.msgs) == 1 for checker in CHECKERS)
    assert len(ALL_MSGS) == 16
