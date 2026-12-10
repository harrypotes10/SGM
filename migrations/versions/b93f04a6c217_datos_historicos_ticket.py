"""Conservar nombre y codigo del producto al confirmar una venta."""
from alembic import op
import sqlalchemy as sa

revision = 'b93f04a6c217'
down_revision = '8fe3a19b7c24'
branch_labels = None
depends_on = None


def upgrade():
    # No inventar nombres/codigos historicos de ventas anteriores.
    op.add_column('detalles_venta', sa.Column('nombre_producto', sa.String(150), nullable=True))
    op.add_column('detalles_venta', sa.Column('codigo_producto', sa.String(50), nullable=True))


def downgrade():
    op.drop_column('detalles_venta', 'codigo_producto')
    op.drop_column('detalles_venta', 'nombre_producto')
