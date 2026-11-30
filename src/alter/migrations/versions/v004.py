"""Observable model call metadata. Never persist credentials or raw provider responses."""

from alembic import op

revision = "004"
down_revision = "003"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("ALTER TABLE budget_entries ADD COLUMN usage TEXT")
    op.execute("ALTER TABLE budget_entries ADD COLUMN model TEXT")
    op.execute("ALTER TABLE budget_entries ADD COLUMN prompt_hash TEXT")


def downgrade():
    for column in ("prompt_hash", "model", "usage"):
        op.execute(f"ALTER TABLE budget_entries DROP COLUMN {column}")
