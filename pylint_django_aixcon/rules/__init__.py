"""Per-rule check implementations (DJA001–DJA013).

Each rule module exposes:

- ``MSGID``  — the pylint numeric message id (block ``99``, reserved for plugins).
- ``MESSAGE`` — the ``(template, symbol, description)`` tuple for the ``msgs`` catalog.
- one or more ``visit_*(checker, node)`` functions invoked by ``DjangoAixconChecker``.
"""
