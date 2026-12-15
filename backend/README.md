# Backend boundary

Planned: Python + FastAPI/Pydantic, SQLAlchemy/Alembic, PostgreSQL, Celery/Redis.
There is no backend implementation, database, authentication or queue yet.

First PR: health endpoint, pinned environment and initial patient/encounter/request
schema with migrations. Next implement server-side object authorization before protected
uploads. PostgreSQL owns run state; tasks need idempotent result commits and safe retries.
Use supported Linux workers; do not assume native Windows Celery support.
