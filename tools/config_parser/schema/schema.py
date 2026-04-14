"""
schema.py — Defines the default values, coercion functions, and valid options for all settings.

Settings whose names begin with '_' are private settings intended for internal use by the parser,
and are not recommended to be modified. However, they can still be changed if the user chooses to do so.
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import Callable, Any

from .validators import Validator, Regex, Enum, Range, Bool, Union
from .coerce import to_bool, to_int, to_size, to_lowercase, to_path


# ── Sentinel ──────────────────────────────────────────────────────────────────

class _Required:
    """Marks a field that has no default and must be supplied by the user."""
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __repr__(self) -> str:
        return "REQUIRED"

REQUIRED = _Required()


# ── Field descriptor ──────────────────────────────────────────────────────────

@dataclass(frozen=True)
class FieldSpec:
    default:   Any
    coerce:    Callable | None
    validator: Validator | None


# ── Schema ────────────────────────────────────────────────────────────────────

SCHEMA: dict[str, FieldSpec] = {

    # ╔══════════════════════════════════════════════════════╗
    # ║                      METADATA                        ║
    # ╚══════════════════════════════════════════════════════╝

    "verbose"               : FieldSpec(False,      to_bool,        Bool),
    "suppress-warnings"     : FieldSpec(False,      to_bool,        Bool),
    "_version"              : FieldSpec("0.1.0",    None,           Regex(r"\d+\.\d+(\.\d+)?")),


    # ╔══════════════════════════════════════════════════════╗
    # ║                  MEMORY MANAGEMENT                   ║
    # ╚══════════════════════════════════════════════════════╝

    "huge-pages"            : FieldSpec(False,      to_lowercase,   Enum("shp", "mthp") | Enum(False)),
#   Not implemented as of version 0.1.0
#   "numa-policy"           : FieldSpec(None,       to_lowercase,   Enum("interleave", "bind", "preferred")),

    "mem-max"               : FieldSpec(None,       to_size,        Range(0, 2**63)),
    "mem-min"               : FieldSpec(None,       to_size,        Range(0, 2**63)),
    "disk-max"              : FieldSpec(None,       to_size,        Range(0, 2**63)),
    "page-size-max"         : FieldSpec("64KB",     to_size,        Range(0, 2**63)),
    "page-size-min"         : FieldSpec("4KB",      to_size,        Range(0, 2**63)),

#   Not implemented as of version 0.1.0
#   "alloc-policy"          : FieldSpec("auto",     to_lowercase,   Enum("")),
    "overcommit-hugepages"  : FieldSpec(0,          to_int,         Range(0, 2**31)),

    "eviction-policy"       : FieldSpec(None,       to_lowercase,   Enum("lru", "lfu", "mru")),
    "eviction-candidates"   : FieldSpec(None,       to_int,         Range(1, 2**31)),
    "eviction-passivation"  : FieldSpec(None,       to_bool,        Bool),

    "_page-pool-size"       : FieldSpec(4096,       to_int,         Range(1, 2**31)),
    "_alloc-alignment"      : FieldSpec(64,         to_int,         Enum(8, 16, 32, 64, 128, 256, 512)),


#   Not implemented as of version 0.1.0
#   # ╔══════════════════════════════════════════════════════╗
#   # ║             CONCURRENCY & TRANSACTIONS               ║
#   # ╚══════════════════════════════════════════════════════╝
#
#   "worker-threads"        : FieldSpec(None,       to_int,         Range(1, 1025)),
#   "max-transactions"      : FieldSpec(64,         to_int,         Range(1, 2**16)),
#   "txn-timeout"           : FieldSpec(5,          to_int,         Range(1, 3601)),
#   "lock-timeout"          : FieldSpec(1,          to_int,         Range(1, 3601)),
#
#   "_lock-table-size"      : FieldSpec(1024,       to_int,         Enum(64, 128, 256, 512, 1024, 2048, 4096)),
#   "_txn-log-capacity"     : FieldSpec(256,        to_int,         Range(1, 2**16)),


    # ╔══════════════════════════════════════════════════════╗
    # ║                    PERSISTENCE                       ║
    # ╚══════════════════════════════════════════════════════╝

    "persistence-policy"    : FieldSpec(None,       to_lowercase,   Enum("snapshot", "wal", "snapshot+wal")),

    "snapshot-save"         : FieldSpec(None,       None,           Regex(r"(\d+:\d+)(\s\d+:\d+)*")), # TODO:
    "snapshot-retain"       : FieldSpec(None,       to_int,         Range(1, 2**31)),
    "snapshot-dir"          : FieldSpec(None,       to_path,        Regex(r"[^\x00]+")),
    "snapshot-interval"     : FieldSpec(None,       to_int,         Range(1, 86_401)),
#   "snapshot-compression"  : FieldSpec(False,      to_bool,        Bool),  Not implemented as of version 0.1.0 

    "wal-sync-policy"       : FieldSpec("everysec", to_lowercase,   Enum("always", "everysec")),
    "_wal-segment-size"     : FieldSpec("64MB",     to_size,        Range(0, 2**63)),
    "wal-max-size"          : FieldSpec(None,       to_size,        Range(0, 2**63)),
    "wal-dir"               : FieldSpec(None,       to_path,        Regex(r"[^\x00]+")),


#   Not implemented as of version 0.1.0
#   # ╔══════════════════════════════════════════════════════╗
#   # ║               NETWORK & CONNECTIONS                  ║
#   # ╚══════════════════════════════════════════════════════╝
#
#   "net-enabled"           : FieldSpec(False,      to_bool,        Bool),
#   "bind-addr"             : FieldSpec("127.0.0.1",None,           Regex(r"\d{1,3}(\.\d{1,3}){3}")),
#   "port"                  : FieldSpec(6380,       to_int,         Range(1, 65_536)),
#   "unix-socket"           : FieldSpec(None,       to_path,        Regex(r"[^\x00]+")),
#   "max-connections"       : FieldSpec(1024,       to_int,         Range(1, 2**16)),
#   "connection-timeout"    : FieldSpec(30,         to_int,         Range(1, 3601)),
#   "tcp-keepalive"         : FieldSpec(60,         to_int,         Range(0, 3601)),


#   Not implemented as of version 0.1.0
#   # ╔══════════════════════════════════════════════════════╗
#   # ║                  SECURITY & AUTH                     ║
#   # ╚══════════════════════════════════════════════════════╝
#
#   "auth-enabled"          : FieldSpec(False,      to_bool,        Bool),
#   "password"              : FieldSpec(None,       None,           Regex(r".{8,}")),
#   "tls-enabled"           : FieldSpec(False,      to_bool,        Bool),
#   "tls-cert-file"         : FieldSpec(None,       to_path,        Regex(r"[^\x00]+")),
#   "tls-key-file"          : FieldSpec(None,       to_path,        Regex(r"[^\x00]+")),
#   "tls-ca-file"           : FieldSpec(None,       to_path,        Regex(r"[^\x00]+")),


#   Not implemented as of version 0.1.0
#   # ╔══════════════════════════════════════════════════════╗
#   # ║                   REPLICATION                        ║
#   # ╚══════════════════════════════════════════════════════╝
#
#   "replication-enabled"   : FieldSpec(False,      to_bool,        Bool),
#   "replication-role"      : FieldSpec(None,       to_lowercase,   Enum("primary", "replica")),
#   "primary-addr"          : FieldSpec(None,       None,           Regex(r"\d{1,3}(\.\d{1,3}){3}")),
#   "primary-port"          : FieldSpec(None,       to_int,         Range(1, 65_536)),
#   "replication-backlog"   : FieldSpec("1MB",      to_size,        Range(0, 2**63)),
#
#   "_replication-heartbeat": FieldSpec(1,          to_int,         Range(1, 61)),


    # ╔══════════════════════════════════════════════════════╗
    # ║            MONITORING & OBSERVABILITY                ║
    # ╚══════════════════════════════════════════════════════╝

    "log-level"             : FieldSpec("info",     to_lowercase,   Enum("debug", "info", "warning", "error")),
    "log-dir"               : FieldSpec(False,      to_path,        Regex(r"[^\x00]+") | Enum(False)),

    "slowlog-threshold"     : FieldSpec(10,         to_int,         Range(0, 60_001)),
    "slowlog-max-entries"   : FieldSpec(128,        to_int,         Range(1, 10_001)),

    "_stats-interval"       : FieldSpec(10,         to_int,         Range(1, 3601)),
    "_metrics-ring-size"    : FieldSpec(512,        to_int,         Range(1, 2**16)),
}