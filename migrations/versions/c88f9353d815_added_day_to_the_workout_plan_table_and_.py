"""Added day to the workout plan table and added constraints in the same table

Revision ID: c88f9353d815
Revises: 78280ec19be0
Create Date: 2026-11-20 13:06:04.360533

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c88f9353d815'
down_revision: Union[str, Sequence[str], None] = '78280ec19be0'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add day temporarily as nullable so existing records can be updated
    op.add_column(
        'workout_plan',
        sa.Column('day', sa.Integer(), nullable=True)
    )

    # Retrieve existing workout plans in order, grouped by program
    connection = op.get_bind()

    workout_plans = connection.execute(
        sa.text("""
            SELECT workout_plan_id, program_id
            FROM workout_plan
            ORDER BY program_id, workout_plan_id
        """)
    ).fetchall()

    # Assign sequential training days to existing plans
    day_counts = {}

    for plan in workout_plans:
        program_id = plan.program_id
        day_counts[program_id] = day_counts.get(program_id, 0) + 1

        connection.execute(
            sa.text("""
                UPDATE workout_plan
                SET day = :day
                WHERE workout_plan_id = :plan_id
            """),
            {
                'day': day_counts[program_id],
                'plan_id': plan.workout_plan_id
            }
        )

    # Make day required and add named constraints
    with op.batch_alter_table('workout_plan') as batch_op:
        batch_op.alter_column(
            'day',
            existing_type=sa.Integer(),
            nullable=False
        )

        batch_op.create_unique_constraint(
            'uq_workout_plan_program_day',
            ['program_id', 'day']
        )

        batch_op.create_check_constraint(
            'ck_workout_plan_day_positive',
            'day > 0'
        )


def downgrade() -> None:
    # Remove the constraints and column added by this migration
    with op.batch_alter_table('workout_plan') as batch_op:
        batch_op.drop_constraint(
            'uq_workout_plan_program_day',
            type_='unique'
        )

        batch_op.drop_constraint(
            'ck_workout_plan_day_positive',
            type_='check'
        )

        batch_op.drop_column('day')

    # ### end Alembic commands ###
