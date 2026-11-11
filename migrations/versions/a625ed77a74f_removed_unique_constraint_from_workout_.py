"""removed unique constraint from workout plan program id

Revision ID: a625ed77a74f
Revises: 3c5e4b16f7ca
Create Date: 2026-11-03 23:00:57.838071

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a625ed77a74f'
down_revision: Union[str, Sequence[str], None] = '3c5e4b16f7ca'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    workout_plan = sa.Table(
        'workout_plan',
        sa.MetaData(),
        sa.Column('workout_plan_id', sa.Integer(), primary_key=True),
        sa.Column('workout_plan_name', sa.String(50), nullable=False),
        sa.Column('workout_plan_description', sa.String(250), nullable=False),
        sa.Column('program_id', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ['program_id'],
            ['training_program.program_id']
        ),
        sa.UniqueConstraint(
            'program_id',
            name='uq_workout_plan_program_id'
        )
    )

    with op.batch_alter_table(
        'workout_plan',
        copy_from=workout_plan
    ) as batch_op:
        batch_op.drop_constraint(
            'uq_workout_plan_program_id',
            type_='unique'
        )


def downgrade() -> None:
    with op.batch_alter_table('workout_plan') as batch_op:
        batch_op.create_unique_constraint(
            'uq_workout_plan_program_id',
            ['program_id']
        )