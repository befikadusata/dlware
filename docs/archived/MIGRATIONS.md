# Database Migrations (Alembic)

Dlware now uses Alembic for schema management.

## Why

- Versioned, auditable schema changes
- Safe promotion across dev/staging/prod
- Avoids implicit schema drift from runtime `create_all()`

## Baseline

- Alembic config: `alembic.ini`
- Migration env: `alembic/env.py`
- Initial migration: `alembic/versions/0001_initial_schema.py`

## Commands

Run from `dlware/` with environment variables set (`DATABASE_URL`, `REDIS_URL`, etc.):

```bash
poetry run alembic upgrade head
poetry run alembic downgrade -1
poetry run alembic revision --autogenerate -m "describe change"
```

## Runtime Behavior

- `AUTO_CREATE_SCHEMA=false` (default): app expects schema already migrated.
- `AUTO_CREATE_SCHEMA=true`: app runs `Base.metadata.create_all()` on startup (dev convenience only).

## Release Rule

Any ORM schema change must include an Alembic migration in `alembic/versions/`.
