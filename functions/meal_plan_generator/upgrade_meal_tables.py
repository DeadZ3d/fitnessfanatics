"""Brings an existing database up to date with the meal planner tables.

`flask --app main init-db` only creates tables that are missing. It never
changes a table that already exists, so a database created before the meal
planner was added still has the old (empty) meal tables. This rebuilds them
from the models in database/models.py.

It never deletes data: if any of the meal planner tables holds rows, it stops
and says so. Users, goals, exercises and everything else are never touched.
"""
from sqlalchemy import inspect, text

from database import models  # noqa: F401  (registers the tables on Base)
from database.database import Base, engine

# Children first, so the tables can be dropped in this order.
MEAL_TABLES = ['meal_plan_items', 'meals', 'meal_plan', 'food_items']


def upgrade_meal_tables():
    """Returns a short message saying what was done."""
    inspector = inspect(engine)
    existing = set(inspector.get_table_names())

    outdated = []
    for name in MEAL_TABLES:
        if name in existing:
            database_columns = {column['name'] for column in inspector.get_columns(name)}
            model_columns = {column.name for column in Base.metadata.tables[name].columns}
            if database_columns != model_columns:
                outdated.append(name)

    tables = [Base.metadata.tables[name] for name in reversed(MEAL_TABLES)]

    if not outdated:
        Base.metadata.create_all(bind=engine, tables=tables)   # only adds missing ones
        return 'The meal planner tables are already up to date.'

    with engine.begin() as connection:
        with_rows = [
            name for name in MEAL_TABLES
            if name in existing and connection.execute(text(f'SELECT COUNT(*) FROM "{name}"')).scalar()
        ]
        if with_rows:
            raise RuntimeError(
                'The meal planner tables are out of date, but these already contain data: '
                + ', '.join(with_rows) + '. Nothing was changed.'
            )
        for name in MEAL_TABLES:
            connection.execute(text(f'DROP TABLE IF EXISTS "{name}"'))

    Base.metadata.create_all(bind=engine, tables=tables)
    return 'Rebuilt the meal planner tables: ' + ', '.join(reversed(MEAL_TABLES)) + '.'
