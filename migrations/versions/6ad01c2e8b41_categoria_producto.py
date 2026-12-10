"""Añadir categoría de producto para RF-22."""
from alembic import op
import sqlalchemy as sa

revision = '6ad01c2e8b41'
down_revision = 'c079b1770c6a'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('productos', sa.Column('categoria', sa.String(100), nullable=False,
                                         server_default='Sin categoria'))


def downgrade():
    op.drop_column('productos', 'categoria')
