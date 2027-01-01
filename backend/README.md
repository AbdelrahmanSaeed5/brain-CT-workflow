# Planned backend

Planned: Python + FastAPI/Pydantic, SQLAlchemy/Alembic, PostgreSQL, Celery/Redis.
This directory describes the planned backend. The local FastAPI and SQLite demo runs separately.

Start with a health endpoint, fixed dependency versions and migrations for patients, encounters and imaging requests. Next implement server-side object authorization before protected
uploads. PostgreSQL owns run state; tasks need idempotent result commits and safe retries.
Use supported Linux workers; do not assume native Windows Celery support.
