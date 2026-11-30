from alembic import op

revision = "005"
down_revision = "004"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""CREATE TABLE quota_entries(id TEXT PRIMARY KEY,run_id TEXT NOT NULL,node TEXT NOT NULL,
        attempt INTEGER NOT NULL,provider TEXT NOT NULL,model TEXT NOT NULL,started INTEGER NOT NULL,
        ceiling INTEGER NOT NULL,input_tokens INTEGER,output_tokens INTEGER,prompt_hash TEXT NOT NULL,
        UNIQUE(run_id,node,attempt), FOREIGN KEY(run_id,node,attempt) REFERENCES attempts(run_id,node,attempt))""")
    op.execute("CREATE INDEX quota_window ON quota_entries(provider,started)")


def downgrade():
    op.execute("DROP TABLE quota_entries")
