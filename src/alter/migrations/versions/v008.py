"""Voluntary attention observations and anonymous rolling quota buckets."""

from alembic import op

revision = "008"
down_revision = "007"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""CREATE TABLE attention_samples(id TEXT PRIMARY KEY,run_id TEXT NOT NULL REFERENCES runs(id),
        category TEXT NOT NULL,seconds INTEGER NOT NULL CHECK(seconds>=0),created INTEGER NOT NULL)""")
    op.execute("""CREATE TABLE retired_quota(provider TEXT NOT NULL,started INTEGER NOT NULL,
        calls INTEGER NOT NULL,tokens INTEGER NOT NULL,PRIMARY KEY(provider,started))""")


def downgrade():
    op.execute("DROP TABLE retired_quota")
    op.execute("DROP TABLE attention_samples")
