"""Version de token para revocar sesiones de usuarios."""
from alembic import op
import sqlalchemy as sa

revision = '8fe3a19b7c24'
down_revision = '6ad01c2e8b41'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('usuarios', sa.Column('token_version', sa.Integer(), nullable=False,
                                        server_default=sa.text('0')))


def downgrade():
    op.drop_column('usuarios', 'token_version')
