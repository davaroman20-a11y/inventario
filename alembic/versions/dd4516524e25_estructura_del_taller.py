"""estructura del taller

Revision ID: dd4516524e25
Revises: 
Create Date: 2026-11-24 08:17:46.925603

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'dd4516524e25'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    tablas = inspector.get_table_names()

    if 'facturas' not in tablas:
        op.create_table('facturas',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('orden_id', sa.Integer(), nullable=False),
        sa.Column('fecha_emision', sa.DateTime(), nullable=False),
        sa.Column('subtotal_repuestos', sa.Float(), nullable=False),
        sa.Column('costo_mano_obra', sa.Float(), nullable=False),
        sa.Column('iva', sa.Float(), nullable=False),
        sa.Column('total_pagar', sa.Float(), nullable=False),
        sa.ForeignKeyConstraint(['orden_id'], ['ordenes.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('orden_id')
        )
        with op.batch_alter_table('facturas', schema=None) as batch_op:
            batch_op.create_index(batch_op.f('ix_facturas_id'), ['id'], unique=False)
    else:
        inspector = sa.inspect(bind)
        indices = {indice['name'] for indice in inspector.get_indexes('facturas')}
        if 'ix_facturas_id' not in indices:
            with op.batch_alter_table('facturas', schema=None) as batch_op:
                batch_op.create_index(batch_op.f('ix_facturas_id'), ['id'], unique=False)

    columnas = {columna['name'] for columna in inspector.get_columns('ordenes')}
    if 'mecanico_id' not in columnas:
        with op.batch_alter_table('ordenes', schema=None) as batch_op:
            batch_op.add_column(sa.Column('mecanico_id', sa.Integer(), nullable=True))
            batch_op.create_foreign_key(
                'fk_ordenes_mecanico_id_mecanicos',
                'mecanicos',
                ['mecanico_id'],
                ['id'],
            )

    # ### end Alembic commands ###


def downgrade() -> None:
    """Downgrade schema."""
    inspector = sa.inspect(op.get_bind())
    if 'ordenes' in inspector.get_table_names():
        columnas = {columna['name'] for columna in inspector.get_columns('ordenes')}
        if 'mecanico_id' in columnas:
            with op.batch_alter_table('ordenes', schema=None) as batch_op:
                batch_op.drop_constraint(
                    'fk_ordenes_mecanico_id_mecanicos',
                    type_='foreignkey',
                )
                batch_op.drop_column('mecanico_id')

    if 'facturas' in inspector.get_table_names():
        indices = {indice['name'] for indice in inspector.get_indexes('facturas')}
        if 'ix_facturas_id' in indices:
            with op.batch_alter_table('facturas', schema=None) as batch_op:
                batch_op.drop_index(batch_op.f('ix_facturas_id'))
        op.drop_table('facturas')
