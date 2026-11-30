"""Successful observations of each required source in an approved version."""

from alembic import op

revision = "002"
down_revision = "001"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""CREATE TABLE checkpoints(contract_id TEXT NOT NULL, version INTEGER NOT NULL,
        source TEXT NOT NULL, items TEXT NOT NULL, PRIMARY KEY(contract_id,version,source),
        FOREIGN KEY(contract_id,version) REFERENCES versions(contract_id,version))""")


def downgrade():
    op.execute("DROP TABLE checkpoints")
