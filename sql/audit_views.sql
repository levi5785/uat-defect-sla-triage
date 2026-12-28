CREATE TABLE uat_cycles (
  cycle_id TEXT PRIMARY KEY, pass_rate_pct REAL NOT NULL,
  critical_blockers INTEGER NOT NULL, release_decision TEXT NOT NULL
);
