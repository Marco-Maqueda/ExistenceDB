"""
invariants.py — Cross-field validation rules for ExistenceDB configuration.

An Invariant describes a relationship between two or more settings.
It has three parts:

    when     — a predicate on the full config dict that triggers this rule.
               Returns True when the rule should be checked.
    check    — a predicate on the full config dict that must be True if `when` fired.
               Returns True when the config is valid.
    message  — the exact error string shown to the user when `check` returns False.

The pipeline evaluates all invariants after field-level validation and default
filling, so every key in `cfg` is already coerced, validated, and present.

Design note: using separate `when` / `check` predicates (rather than a single
callable) makes it easy to tell the user exactly what the problem is — the
`message` is authored next to the rule that produced it, not generated at
runtime from generic logic.
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class Invariant:
    when:    Callable[[dict], bool]     # trigger: should this rule be enforced?
    check:   Callable[[dict], bool]     # condition: is the config valid?
    message: str                        # error shown when check returns False


def _is_set(cfg: dict, key: str) -> bool:
    """True if key has a non-None, non-False value (i.e. actively configured)."""
    v = cfg.get(key)
    return v is not None and v is not False


INVARIANTS: list[Invariant] = [

    # ╔══════════════════════════════════════════════════════╗
    # ║                  MEMORY MANAGEMENT                   ║
    # ╚══════════════════════════════════════════════════════╝

    Invariant(
        when    = lambda cfg: _is_set(cfg, "mem-min") and _is_set(cfg, "mem-max"),
        check   = lambda cfg: cfg["mem-min"] <= cfg["mem-max"],
        message = "'mem-min' must be less than or equal to 'mem-max'.",
    ),
    Invariant(
        when    = lambda cfg: _is_set(cfg, "page-size-min") and _is_set(cfg, "page-size-max"),
        check   = lambda cfg: cfg["page-size-min"] <= cfg["page-size-max"],
        message = "'page-size-min' must be less than or equal to 'page-size-max'.",
    ),
    Invariant(
        when    = lambda cfg: cfg.get("overcommit-hugepages", 0) > 0,
        check   = lambda cfg: _is_set(cfg, "huge-pages"),
        message = "'overcommit-hugepages > 0' requires 'huge-pages' to be set to "
                  "'shp' or 'mthp'.",
    ),
    Invariant(
        when    = lambda cfg: _is_set(cfg, "eviction-policy"),
        check   = lambda cfg: _is_set(cfg, "mem-max"),
        message = "'eviction-policy' is set but 'mem-max' is None. "
                  "Eviction only triggers when a memory ceiling is defined.",
    ),
    Invariant(
        when    = lambda cfg: _is_set(cfg, "eviction-candidates"),
        check   = lambda cfg: _is_set(cfg, "eviction-policy"),
        message = "'eviction-candidates' is set but 'eviction-policy' is None. "
                  "Set an eviction policy first.",
    ),
    Invariant(
        when    = lambda cfg: cfg.get("eviction-passivation") is True,
        check   = lambda cfg: _is_set(cfg, "eviction-policy"),
        message = "'eviction-passivation = true' requires 'eviction-policy' to be set.",
    ),
    Invariant(
        when    = lambda cfg: cfg.get("eviction-passivation") is True,
        check   = lambda cfg: _is_set(cfg, "save-dir"),
        message = "'eviction-passivation = true' requires 'save-dir' to be set "
                  "(passivated keys are written to disk).",
    ),


#   Not implemented as of version 0.1.0
#   # ╔══════════════════════════════════════════════════════╗
#   # ║             CONCURRENCY & TRANSACTIONS               ║
#   # ╚══════════════════════════════════════════════════════╝


    # ╔══════════════════════════════════════════════════════╗
    # ║                    PERSISTENCE                       ║
    # ╚══════════════════════════════════════════════════════╝

    Invariant(
        when    = lambda cfg: cfg.get("wal-enabled") is True,
        check   = lambda cfg: cfg.get("persistence-policy") in ("wal", "snapshot+wal"),
        message = "'wal-enabled = true' requires 'persistence-policy' to be "
                  "'wal' or 'snapshot+wal'.",
    ),
    Invariant(
        when    = lambda cfg: _is_set(cfg, "wal-dir"),
        check   = lambda cfg: cfg.get("wal-enabled") is True,
        message = "'wal-dir' is set but 'wal-enabled' is False. "
                  "Enable WAL first: wal-enabled = true",
    ),
    Invariant(
        when    = lambda cfg: _is_set(cfg, "wal-max-size"),
        check   = lambda cfg: cfg.get("wal-enabled") is True,
        message = "'wal-max-size' is set but 'wal-enabled' is False. "
                  "Enable WAL first: wal-enabled = true",
    ),
    Invariant(
        when    = lambda cfg: cfg.get("wal-sync-policy") == "always",
        check   = lambda cfg: cfg.get("wal-enabled") is True,
        message = "'wal-sync-policy = always' requires 'wal-enabled = true'.",
    ),
    Invariant(
        when    = lambda cfg: cfg.get("snapshot-enabled") is True,
        check   = lambda cfg: cfg.get("persistence-policy") in ("snapshot", "snapshot+wal"),
        message = "'snapshot-enabled = true' requires 'persistence-policy' to be "
                  "'snapshot' or 'snapshot+wal'.",
    ),
    Invariant(
        when    = lambda cfg: _is_set(cfg, "snapshot-dir"),
        check   = lambda cfg: cfg.get("snapshot-enabled") is True,
        message = "'snapshot-dir' is set but 'snapshot-enabled' is False. "
                  "Enable snapshots first: snapshot-enabled = true",
    ),
    Invariant(
        when    = lambda cfg: _is_set(cfg, "snapshot-save"),
        check   = lambda cfg: cfg.get("snapshot-enabled") is True,
        message = "'snapshot-save' is set but 'snapshot-enabled' is False. "
                  "Enable snapshots first: snapshot-enabled = true",
    ),
    Invariant(
        when    = lambda cfg: _is_set(cfg, "snapshot-retain"),
        check   = lambda cfg: cfg.get("snapshot-enabled") is True,
        message = "'snapshot-retain' is set but 'snapshot-enabled' is False. "
                  "Enable snapshots first: snapshot-enabled = true",
    ),
    Invariant(
        when    = lambda cfg: _is_set(cfg, "snapshot-interval"),
        check   = lambda cfg: cfg.get("snapshot-enabled") is True,
        message = "'snapshot-interval' is set but 'snapshot-enabled' is False. "
                  "Enable snapshots first: snapshot-enabled = true",
    ),
    Invariant(
        when    = lambda cfg: cfg.get("snapshot-compression") is True,
        check   = lambda cfg: cfg.get("snapshot-enabled") is True,
        message = "'snapshot-compression = true' requires 'snapshot-enabled = true'.",
    ),


#   Not implemented as of version 0.1.0
#   # ╔══════════════════════════════════════════════════════╗
#   # ║               NETWORK & CONNECTIONS                  ║
#   # ╚══════════════════════════════════════════════════════╝


#   Not implemented as of version 0.1.0
#   # ╔══════════════════════════════════════════════════════╗
#   # ║                  SECURITY & AUTH                     ║
#   # ╚══════════════════════════════════════════════════════╝
#
#   Invariant(
#       when    = lambda cfg: cfg.get("tls-enabled") is True,
#       check   = lambda cfg: _is_set(cfg, "tls-cert-file"),
#       message = "'tls-enabled = true' requires 'tls-cert-file' to be set.",
#   ),
#   Invariant(
#       when    = lambda cfg: cfg.get("tls-enabled") is True,
#       check   = lambda cfg: _is_set(cfg, "tls-key-file"),
#       message = "'tls-enabled = true' requires 'tls-key-file' to be set.",
#   ),
#   Invariant(
#       when    = lambda cfg: _is_set(cfg, "tls-cert-file"),
#       check   = lambda cfg: cfg.get("tls-enabled") is True,
#       message = "'tls-cert-file' is set but 'tls-enabled' is False.",
#   ),


#   Not implemented as of version 0.1.0
#   # ╔══════════════════════════════════════════════════════╗
#   # ║                   REPLICATION                        ║
#   # ╚══════════════════════════════════════════════════════╝
#
#   Invariant(
#       when    = lambda cfg: cfg.get("replication-enabled") is True,
#       check   = lambda cfg: _is_set(cfg, "replication-role"),
#       message = "'replication-enabled = true' requires 'replication-role' to be set.",
#   ),
#   Invariant(
#       when    = lambda cfg: cfg.get("replication-role") == "replica",
#       check   = lambda cfg: _is_set(cfg, "primary-addr"),
#       message = "'replication-role = replica' requires 'primary-addr' to be set.",
#   ),
#   Invariant(
#       when    = lambda cfg: cfg.get("replication-role") == "replica",
#       check   = lambda cfg: _is_set(cfg, "primary-port"),
#       message = "'replication-role = replica' requires 'primary-port' to be set.",
#   ),
#   Invariant(
#       when    = lambda cfg: _is_set(cfg, "primary-addr"),
#       check   = lambda cfg: cfg.get("replication-enabled") is True,
#       message = "'primary-addr' is set but 'replication-enabled' is False.",
#   ),


    # ╔══════════════════════════════════════════════════════╗
    # ║            MONITORING & OBSERVABILITY                ║
    # ╚══════════════════════════════════════════════════════╝

    Invariant(
        when    = lambda cfg: _is_set(cfg, "log-file"),
        check   = lambda cfg: cfg.get("logging-enabled") is True,
        message = "'log-file' is set but 'logging-enabled' is False. "
                  "Enable logging first: logging-enabled = true",
    ),
    Invariant(
        when    = lambda cfg: cfg.get("log-level") != "info",
        check   = lambda cfg: cfg.get("logging-enabled") is True,
        message = "'log-level' is set to a non-default value but 'logging-enabled' "
                  "is False. Enable logging first: logging-enabled = true",
    ),
    Invariant(
        when    = lambda cfg: cfg.get("slowlog-threshold") != 10,
        check   = lambda cfg: cfg.get("slowlog-enabled") is True,
        message = "'slowlog-threshold' is set to a non-default value but "
                  "'slowlog-enabled' is False. Enable slow log first: slowlog-enabled = true",
    ),
    Invariant(
        when    = lambda cfg: cfg.get("slowlog-max-entries") != 128,
        check   = lambda cfg: cfg.get("slowlog-enabled") is True,
        message = "'slowlog-max-entries' is set to a non-default value but "
                  "'slowlog-enabled' is False. Enable slow log first: slowlog-enabled = true",
    ),
]