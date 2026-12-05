import argparse

from sqlalchemy import text

from resume_optimizer.config import SETTINGS
from resume_optimizer.db.connection import get_app_session

def register(subparsers) -> None:
  parser = subparsers.add_parser(
    "init_db",
    help="Create the application tables (the database itself must already exist)",
  )

  parser.set_defaults(handler=execute)

def execute(args: argparse.Namespace) -> None:
  schema = SETTINGS.SCHEMA_PATH.read_text(encoding="utf-8")
  statements = [statement.strip() for statement in schema.split(";") if statement.strip()]

  with get_app_session() as session:
    for statement in statements:
      session.execute(text(statement))
    session.commit()

    tables = session.execute(text("show tables")).scalars().all()
    stages = session.execute(text("select count(*) from stages")).scalar()

  print(f"Schema applied. Tables: {', '.join(tables)}")
  print(f"Stages seeded: {stages}")
