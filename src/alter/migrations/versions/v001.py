"""Initial local responsibility and execution state."""

from alembic import op

revision = "001"
down_revision = None
branch_labels = None
depends_on = None

TABLES = {
    "contracts": """id TEXT PRIMARY KEY, workspace_id TEXT NOT NULL DEFAULT 'local',
        status TEXT NOT NULL CHECK(status IN ('DRAFT','ACTIVE','PAUSED')),
        active_version INTEGER, next_due INTEGER""",
    "versions": """contract_id TEXT NOT NULL REFERENCES contracts(id), version INTEGER NOT NULL,
        spec TEXT NOT NULL, hash TEXT NOT NULL, PRIMARY KEY(contract_id,version)""",
    "runs": """id TEXT PRIMARY KEY, contract_id TEXT NOT NULL, version INTEGER NOT NULL,
        slot TEXT NOT NULL, state TEXT NOT NULL, deadline INTEGER NOT NULL, snapshot TEXT NOT NULL,
        FOREIGN KEY(contract_id,version) REFERENCES versions(contract_id,version),
        UNIQUE(contract_id,version,slot)""",
    "tasks": """run_id TEXT NOT NULL REFERENCES runs(id), node TEXT NOT NULL, spec TEXT NOT NULL,
        state TEXT NOT NULL, owner TEXT, expires INTEGER, tries INTEGER NOT NULL DEFAULT 0,
        result TEXT, PRIMARY KEY(run_id,node)""",
    "attempts": """run_id TEXT NOT NULL, node TEXT NOT NULL, attempt INTEGER NOT NULL,
        owner TEXT NOT NULL, state TEXT NOT NULL, started INTEGER NOT NULL, ended INTEGER,
        PRIMARY KEY(run_id,node,attempt), FOREIGN KEY(run_id,node) REFERENCES tasks(run_id,node)""",
    "artifacts": """run_id TEXT PRIMARY KEY REFERENCES runs(id), digest TEXT NOT NULL, report TEXT NOT NULL""",
    "audit_events": """id INTEGER PRIMARY KEY, contract_id TEXT NOT NULL REFERENCES contracts(id),
        run_id TEXT REFERENCES runs(id), kind TEXT NOT NULL, at INTEGER NOT NULL""",
}


def upgrade():
    for name, columns in TABLES.items():
        op.execute(f"CREATE TABLE {name} ({columns})")
    op.execute("CREATE INDEX run_queue ON runs(state,deadline)")
    op.execute("CREATE INDEX trigger_queue ON contracts(status,next_due)")
    op.execute("""CREATE TRIGGER immutable_version BEFORE UPDATE ON versions
                  BEGIN SELECT RAISE(ABORT,'immutable contract version'); END""")


def downgrade():
    for name in reversed(TABLES):
        op.execute(f"DROP TABLE {name}")
