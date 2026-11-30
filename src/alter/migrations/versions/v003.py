"""Snapshot history, source rate gates and a per-attempt cost ledger."""

from alembic import op

revision = "003"
down_revision = "002"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("ALTER TABLE runs ADD COLUMN history TEXT")
    op.execute(
        """CREATE TABLE source_slots(source TEXT PRIMARY KEY,next_allowed INTEGER NOT NULL)"""
    )
    op.execute("""CREATE TABLE budget_entries(id TEXT PRIMARY KEY,run_id TEXT NOT NULL,node TEXT NOT NULL,
        attempt INTEGER NOT NULL,day INTEGER NOT NULL,reserved INTEGER NOT NULL CHECK(reserved>0),
        actual INTEGER CHECK(actual>=0),state TEXT NOT NULL CHECK(state IN ('RESERVED','UNKNOWN','SETTLED')),
        FOREIGN KEY(run_id,node,attempt) REFERENCES attempts(run_id,node,attempt), UNIQUE(run_id,node,attempt))""")
    op.execute("CREATE INDEX day_spend ON budget_entries(day)")


def downgrade():
    op.execute("DROP TABLE budget_entries")
    op.execute("DROP TABLE source_slots")
    op.execute("ALTER TABLE runs DROP COLUMN history")
