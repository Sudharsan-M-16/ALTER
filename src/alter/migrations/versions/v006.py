from alembic import op

revision = "006"
down_revision = "005"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""CREATE TABLE decisions(id TEXT PRIMARY KEY,contract_id TEXT NOT NULL REFERENCES contracts(id),
        version INTEGER NOT NULL,run_id TEXT NOT NULL REFERENCES runs(id),kind TEXT NOT NULL,reason TEXT NOT NULL,
        dedupe TEXT NOT NULL UNIQUE,state TEXT NOT NULL,occurrences INTEGER NOT NULL,created INTEGER NOT NULL,
        expires INTEGER NOT NULL,payload TEXT NOT NULL)""")
    op.execute("""CREATE TABLE feedback(id TEXT PRIMARY KEY,run_id TEXT NOT NULL REFERENCES runs(id),
        version INTEGER NOT NULL,previous TEXT NOT NULL,proposed TEXT NOT NULL,state TEXT NOT NULL)""")


def downgrade():
    op.execute("DROP TABLE feedback")
    op.execute("DROP TABLE decisions")
