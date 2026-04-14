# ExistenceDB Settings Reference

---

## Metadata

| Setting | Default | Valid values | Description |
|---|---|---|---|
| `verbose` | `false` | `true` / `false` | Print detailed diagnostic output to stdout. |
| `suppress-warnings` | `false` | `true` / `false` | Silence non-fatal startup warnings. |
| `_version` | `"0.1.0"` | `"MAJOR.MINOR"` or `"MAJOR.MINOR.PATCH"` | Config-file format version. Internal — do not change unless upgrading. |

---

## Memory Management

| Setting | Default | Valid values | Description |
|---|---|---|---|
| `huge-pages` | `false` | `false`, `"shp"`, `"mthp"` | Huge-page strategy for the buffer pool. `shp` = standard huge pages. `mthp` = multi-size transparent huge pages. `false` = disabled. |
| `mem-max` | `None` | Integer bytes or size string (e.g. `"4GiB"`) | Hard ceiling on RAM usage. `None` = unlimited. |
| `mem-min` | `None` | Integer bytes or size string | Memory to reserve at startup. `None` = OS decides. Must be ≤ `mem-max`. |
| `disk-max` | `None` | Integer bytes or size string | Max disk space consumed by persistence files. `None` = unlimited. |
| `page-size-max` | `"64KB"` | Size string, ≥ `page-size-min` | Largest page the buffer pool will allocate. |
| `page-size-min` | `"4KB"` | Size string, ≤ `page-size-max` | Smallest page the buffer pool will allocate. |
| `alloc-policy` | `"auto"` | `"auto"`, `"jemalloc"`, `"tcmalloc"`, `"libc"` | Userspace allocator backend. |
| `overcommit-hugepages` | `0` | Integer ≥ 0 | Huge pages to pre-fault beyond the current working set. Requires `huge-pages` to be set. |
| `eviction-policy` | `None` | `"lru"`, `"lfu"`, `"mru"`, `None` | Key eviction strategy when `mem-max` is reached. `None` = raise an error instead of evicting. Requires `mem-max` to be set. |
| `eviction-candidates` | `None` | Integer 1 – 2³¹ | Keys sampled per eviction round. Requires `eviction-policy` to be set. |
| `eviction-passivation` | `None` | `true` / `false` | Save evicted keys to `save-dir` rather than discarding them. Requires `eviction-policy` and `save-dir`. |
| `_page-pool-size` | `4096` | Integer 1 – 2³¹ | Total pages in the buffer pool. Internal. |
| `_alloc-alignment` | `64` | `8`, `16`, `32`, `64`, `128`, `256`, `512` | Internal allocation alignment boundary (bytes). Must be a power of 2. Internal. |

### Size string format

Size strings are accepted everywhere a byte count is expected:

```
4096          → 4096 bytes (bare integer)
4KB           → 4 000 bytes  (SI decimal)
4KiB          → 4 096 bytes  (IEC binary)
64MB          → 64 000 000 bytes
1GiB          → 1 073 741 824 bytes
```

Accepted units: `B`, `KB`, `KiB`, `MB`, `MiB`, `GB`, `GiB`, `TB`, `TiB` (case-insensitive).

---

## Persistence

| Setting | Default | Valid values | Description |
|---|---|---|---|
| `persistence-policy` | `None` | `"snapshot"`, `"wal"`, `"snapshot+wal"`, `None` | When and how to persist data. `None` = purely in-memory. |
| `save-dir` | `None` | Path string | Parent directory for snapshot and WAL files. Required by `eviction-passivation`. |
| `snapshot-enabled` | `false` | `true` / `false` | Enable periodic snapshots. Requires `persistence-policy = "snapshot"` or `"snapshot+wal"`. |
| `snapshot-save` | `None` | Space-separated `seconds:changes` pairs | Snapshot schedule. E.g. `"3600:1 300:100"` means: snapshot after 3600 s if ≥ 1 key changed, or after 300 s if ≥ 100 changed. Requires `snapshot-enabled`. |
| `snapshot-retain` | `None` | Integer 1 – 2³¹ | Number of snapshots to keep on disk before rotating. Requires `snapshot-enabled`. |
| `snapshot-dir` | `None` | Path string | Directory for snapshot files. Falls back to `save-dir` when `None`. Requires `snapshot-enabled`. |
| `snapshot-interval` | `None` | Integer 1 – 86 401 (seconds) | Seconds between automatic snapshots. `None` = manual only. Requires `snapshot-enabled`. |
| `snapshot-compression` | `false` | `true` / `false` | Compress snapshot files on disk. Requires `snapshot-enabled`. |
| `wal-enabled` | `false` | `true` / `false` | Enable write-ahead log for crash recovery. Requires `persistence-policy = "wal"` or `"snapshot+wal"`. |
| `wal-sync-policy` | `"everysec"` | `"always"`, `"everysec"` | How often the WAL is fsynced to disk. `always` = after every write (safest, slowest). `everysec` = once per second. Requires `wal-enabled` if changed from the default. |
| `_wal-segment-size` | `"64MB"` | Size string | Size of a single WAL segment file. Internal. |
| `wal-max-size` | `None` | Size string | Maximum total WAL size before triggering compaction. `None` = unbounded. Requires `wal-enabled`. |
| `wal-dir` | `None` | Path string | Directory for WAL files. Falls back to `save-dir` when `None`. Requires `wal-enabled`. |

---

## Monitoring & Observability

| Setting | Default | Valid values | Description |
|---|---|---|---|
| `logging-enabled` | `false` | `true` / `false` | Write log output to a file or stdout. |
| `log-level` | `"info"` | `"debug"`, `"info"`, `"warning"`, `"error"` | Minimum severity level to emit. Requires `logging-enabled` if changed from the default. |
| `log-file` | `false` | Path string or `false` | Path to the log file. `false` = write to stdout. Requires `logging-enabled`. |
| `slowlog-enabled` | `false` | `true` / `false` | Record queries that exceed `slowlog-threshold`. |
| `slowlog-threshold` | `10` | Integer 0 – 60 000 (ms) | Minimum query duration (milliseconds) that triggers a slow-log entry. Requires `slowlog-enabled` if changed from the default. |
| `slowlog-max-entries` | `128` | Integer 1 – 10 000 | Maximum slow-log entries retained in memory. Requires `slowlog-enabled` if changed from the default. |
| `_stats-interval` | `10` | Integer 1 – 3600 (seconds) | How often internal counters are aggregated. Internal. |
| `_metrics-ring-size` | `512` | Integer 1 – 65 535 | Historical data-points retained per metric. Internal. |

---

## Not yet implemented

The following feature groups are defined in the schema but disabled as of version 0.1.0. Settings listed here will be rejected if supplied to the current version.

- **Concurrency & Transactions** — `worker-threads`, `max-transactions`, `txn-timeout`, `lock-timeout`, `_lock-table-size`, `_txn-log-capacity`
- **Network & Connections** — `net-enabled`, `bind-addr`, `port`, `unix-socket`, `max-connections`, `connection-timeout`, `tcp-keepalive`
- **Security & Auth** — `auth-enabled`, `password`, `tls-enabled`, `tls-cert-file`, `tls-key-file`, `tls-ca-file`
- **Replication** — `replication-enabled`, `replication-role`, `primary-addr`, `primary-port`, `replication-backlog`, `_replication-heartbeat`
- **NUMA** — `numa-policy`

---

## Cross-field rules (invariants)

The following relationships are enforced after individual field validation. Violating any of them produces a specific error message telling you exactly what to fix.

- Any WAL-specific setting (`wal-dir`, `wal-max-size`, non-default `wal-sync-policy`) requires `wal-enabled = true`.
- `wal-enabled = true` requires `persistence-policy` to be `"wal"` or `"snapshot+wal"`.
- Any snapshot-specific setting (`snapshot-dir`, `snapshot-save`, `snapshot-retain`, `snapshot-interval`, `snapshot-compression = true`) requires `snapshot-enabled = true`.
- `snapshot-enabled = true` requires `persistence-policy` to be `"snapshot"` or `"snapshot+wal"`.
- `eviction-policy` requires `mem-max` to be set.
- `eviction-candidates` requires `eviction-policy` to be set.
- `eviction-passivation = true` requires both `eviction-policy` and `save-dir`.
- `mem-min` ≤ `mem-max` when both are set.
- `page-size-min` ≤ `page-size-max`.
- `overcommit-hugepages > 0` requires `huge-pages` to be set.
- `log-file` and non-default `log-level` require `logging-enabled = true`.
- Non-default `slowlog-threshold` or `slowlog-max-entries` require `slowlog-enabled = true`.