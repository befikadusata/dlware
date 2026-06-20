# Backend Structure (Simple DDD-Oriented)

This repository keeps a pragmatic, non-overengineered DDD-style structure:

- `src/domain/`
  - Core business entities and concepts.
  - `entities.py` contains SQLAlchemy entities (`Tenant`, `Invoice`, etc.).

- `src/application/`
  - Use-cases and orchestration services (currently incremental adoption).
  - Existing service modules in `src/` can be moved here gradually.

- `src/infrastructure/`
  - External system adapters (DB, Redis, EIMS, OpenBao, messaging).
  - Includes:
    - `database.py`
    - `eims_client.py`
    - `openbao_client.py`
    - `celery_app.py`

- `src/models/`
  - Compatibility package for API schemas + entity exports.
  - Keeps existing imports stable (`from src.models import Tenant`, etc.).

- `src/interfaces/http/`
  - HTTP routers and transport concerns.
  - `routers/invoices.py`, `routers/tenants.py`, `routers/system.py`.
  - `src/main.py` now focuses on app bootstrap, middleware, and router wiring.

## Compatibility Policy

To avoid breaking existing code while improving structure:

1. We moved ORM entities from `src/models.py` to `src/domain/entities.py`.
2. We preserved import compatibility via `src/models/__init__.py` re-exports.
3. We moved core adapters to `src/infrastructure/*`.
4. We preserved old adapter import paths (`src/database.py`, etc.) as wrappers.
5. Internal modules are gradually being updated to import domain/infrastructure modules directly.

This lets the codebase evolve safely without a big-bang rewrite.
