from alembic import op

revision = "007"
down_revision = "006"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("CREATE TABLE garbage_objects(digest TEXT PRIMARY KEY)")


def downgrade():
    op.execute("DROP TABLE garbage_objects")
