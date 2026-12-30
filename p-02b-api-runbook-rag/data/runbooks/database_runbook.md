# Database Operations & Troubleshooting Runbook (Category: database)

## Scope & Ownership
- **Services Covered:** Primary PostgreSQL (RDS / self-hosted), Read Replicas, PgBouncer connection pooler, MySQL legacy tables, Redis cache layer.
- **Primary Escalation:** Database / Backend On-Call.
- **SLA Targets:** Failover verification < 2 min; lock-wait mitigation < 15 min.

## Severity Matrix
- **SEV-1:** Primary DB unreachable, write outage, or replication lag causing data corruption risk.
- **SEV-2:** Connection pool exhaustion (`FATAL: sorry, too many clients`), p99 query latency > 2s, or replica lag > 30s.
- **SEV-3:** Single slow report query, bloat warning, or non-blocking index build delay.

## Common Incidents & Resolution Procedures

### INC-DB-01: Connection Pool Exhausted / Too Many Clients
- **Symptoms:** App errors `remaining connection slots are reserved`, `QueuePool limit of size X reached`, or PgBouncer `no more connections allowed`.
- **Likely Causes:**
  1. Traffic spike opening more DB connections than `max_connections` / pool ceiling.
  2. Leaked transactions (`idle in transaction`) holding connections open.
  3. Missing PgBouncer in front of horizontally scaled workers.
- **Diagnosis Steps:**
  1. Check active sessions and states in PostgreSQL (`active`, `idle`, `idle in transaction`).
  2. Check pool utilization metrics in PgBouncer (`cl_active`, `sv_active`, `maxwait`).
- **Remediation:**
  - Terminate long-running `idle in transaction` sessions exceeding `idle_in_transaction_session_timeout`.
  - Reduce per-pod SQLAlchemy `pool_size` / `max_overflow` during scale-out events.
  - Route short-lived API traffic through PgBouncer transaction pooling.

### INC-DB-02: Slow Queries, Sequential Scans & CPU Saturation
- **Symptoms:** DB CPU near 90-100%, disk IOPS pegged, API timeouts on read/write endpoints.
- **Likely Causes:**
  1. Missing composite index or leading wildcard `LIKE '%term%'` predicates.
  2. Stale planner statistics (`ANALYZE` lagging after bulk imports).
  3. Parameter sniffing / unselective ORM joins.
- **Diagnosis Steps:**
  1. Pull top queries by total and mean execution time (`pg_stat_statements`).
  2. Run `EXPLAIN (ANALYZE, BUFFERS)` in staging or read-only replica context.
- **Remediation:**
  - Add targeted index using `CREATE INDEX CONCURRENTLY` (never blocking table lock in prod).
  - Temporarily throttle heavy batch/export jobs or move reporting to read replica.

### INC-DB-03: Deadlocks & Lock Contention During Writes
- **Symptoms:** `deadlock detected` errors, `Lock wait timeout exceeded`, checkout/order retries spiking.
- **Likely Causes:**
  1. Two transactions updating overlapping rows in inconsistent order.
  2. Long-running migration (`ALTER TABLE` requiring `ACCESS EXCLUSIVE` lock).
- **Diagnosis Steps:**
  1. Inspect blocking/blocked PIDs via `pg_locks` and `pg_stat_activity`.
  2. Identify pending DDL migrations waiting on lock queue.
- **Remediation:**
  - Cancel offending migration/query only after confirming safe rollback impact.
  - Enforce deterministic primary-key ordering in application transactions and keep transactions short.

### INC-DB-04: Replication Lag & Read-Your-Own-Writes Stale Reads
- **Symptoms:** Users create/update a record and immediately see old data on `GET`.
- **Likely Causes:**
  1. Heavy analytical query running on read replica.
  2. Large bulk `UPDATE`/`DELETE` generating WAL spikes.
- **Remediation:**
  - Route post-write confirmation reads to primary for critical flows.
  - Pause non-urgent ETL jobs until lag returns within SLA.

### INC-DB-05: Disk Space / WAL Bloat & Failed Migrations
- **Symptoms:** Storage > 85% full, `could not extend file`, or Alembic/migration lock stuck.
- **Diagnosis Steps:**
  1. Check table + index sizes, dead tuples (autovacuum lag), and replication slots retaining WAL.
- **Remediation:**
  - Drop unused/orphaned replication slots after confirming consumer offset.
  - Expand volume capacity (if supported online) and tune autovacuum thresholds for hot tables.
  - Never manually edit applied migration history without DBA review.

## Backup, Restore & Failover Notes
- Verify automated snapshots and PITR (Point-In-Time Recovery) retention before destructive maintenance.
- After failover, confirm sequence values, read-replica re-attachment, and DNS/endpoint propagation.