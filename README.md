# Dlware — EIMS Integration Middleware

[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)
[![Python Version](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/downloads/release/python-3120/)
[![Framework](https://img.shields.io/badge/FastAPI-0.110.0-green.svg)](https://fastapi.tiangolo.com/)

**Dlware** is a high-performance middleware designed to abstract the complexities of Ethiopia's **Electronic Invoice Management System (EIMS)**. It provides a simplified, highly reliable REST API for POS/ERP software while strictly satisfying EIMS requirements including **RSA signing with INSA certificates**, **sequential document numbering**, and **linear Invoice Reference Number (IRN) chaining**.

---

## 🌟 Key Features & Architectural Patterns

### 1. The Sequential Manager (Redlock Concurrency)
EIMS mandates that each invoice for a specific Taxpayer Identification Number (TIN) must contain a reference to the `PreviousIrn` of the immediately preceding invoice. This creates a strict linear dependency (FIFO sequence) that prevents concurrent, out-of-order processing.
- **Strict FIFO Queueing:** Dlware uses a distributed lock strategy built on **Redis Redlock**, keyed by `tenant_id`. 
- **High Concurrency:** While invoices for the *same* tenant are locked and processed sequentially to maintain chain integrity, invoices for *different* tenants are processed in parallel across the cluster.
- **Lock Renewal:** Includes background lock extension to handle temporary network delays without releasing sequence locks prematurely.

### 2. "Zero-Key Exposure" Cryptographic Security
Security of cryptographic private keys is critical since they represent legal business identities. 
- **OpenBao Transit Engine:** Dlware uses **OpenBao** (an open-source fork of HashiCorp Vault) to manage private keys. Private keys are never loaded into the application's memory or written to disk.
- **Remote Hashing/Signing:** The middleware computes the SHA-512 hash of the invoice locally and sends only the hash to OpenBao. OpenBao signs the hash internally and returns the signature. Even if the application server is fully compromised, the attacker cannot steal the private signing keys.

### 3. Transactional Outbox Pattern
To prevent data loss and duplicate submissions during EIMS API downtime or latency spikes:
- **Local Staging:** Invoices are recorded in PostgreSQL as `PENDING` alongside a transactional outbox record in a single atomic database transaction.
- **Background Worker:** A background Celery worker processes the outbox record, signs the invoice, and submits it to EIMS.
- **Exponential Backoff:** If EIMS returns a gateway or rate-limiting error, the worker retries the submission with exponential backoff while locking the sequence to preserve correct chaining order.

### 4. Pragmatic DDD-Oriented Architecture
The codebase adopts a clean Domain-Driven Design (DDD) layout to isolate business entities, use-cases, and infrastructures:
- `src/domain/`: Core business entities (TINs, tenants, invoice chains, database schemas).
- `src/application/`: Orchestration use-cases and units of work (e.g., invoice registration flow).
- `src/infrastructure/`: Low-level adapters for PostgreSQL (database.py), Redis, OpenBao (openbao_client.py), and Celery (celery_app.py).
- `src/interfaces/`: Entry points including HTTP APIs (FastAPI) and background task triggers.

---

## ⚙️ Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| **Core Framework** | FastAPI (Python 3.12) | High-performance asynchronous REST API |
| **Database** | PostgreSQL 15 | Relational storage for invoices, tenants, and logs |
| **Migrations** | Alembic | Versioned schema migration management |
| **Cache & Locks** | Redis 7 | Distributed locking (Redlock) and idempotency caching |
| **Queue & Worker** | Celery | Asynchronous job runner for processing invoice submissions |
| **Key Management** | OpenBao 1.14 | Secure cryptographic transit engine (Zero-Key exposure) |
| **Frontend Portal** | Next.js + Tailwind CSS | Admin dashboard for managing tenants, certificates, and logs |
| **Monitoring** | Prometheus & Sentry | Live metrics collection and application exception tracking |

---

## 📐 System Architecture

The following diagram illustrates how clients interact with the middleware and how Dlware handles signing and EIMS submission asynchronously and securely:

```mermaid
graph TD
    Client[POS / ERP / Portal Client] -->|1. Submit Invoice Payload| API[FastAPI Gateway]
    API -->|2. Check Idempotency & Rate Limit| Redis[(Redis)]
    API -->|3. Save Invoice as PENDING| DB[(PostgreSQL)]
    API -->|4. Dispatch Job| Queue[Celery Queue / Redis]
    Queue -->|5. Process Job| Worker[Celery Worker]
    Worker -->|6. Acquire Tenant Redlock| Redis
    Worker -->|7. Get Last Chain State| DB
    Worker -->|"8. Request Signature (SHA-512 Hash)"| OpenBao[OpenBao Transit Engine]
    OpenBao -->|9. Return Cryptographic Signature| Worker
    Worker -->|10. Submit Signed Invoice| EIMS[MoR EIMS API]
    EIMS -->|"11. Acknowledge with IRN & QR URL"| Worker
    Worker -->|"12. Update Chain & Finalize Status"| DB
    Worker -->|13. Release Tenant Lock| Redis
```

---

## 📁 Repository Structure

```
dlware/
├── alembic/                 # Alembic database migration scripts
├── docs/
│   └── archived/            # Technical specifications, roadmaps, and requirements
├── portal/                  # Next.js web dashboard code
├── src/                     # Backend application code
│   ├── application/         # Core business use-cases and orchestration services
│   ├── domain/              # Entities, models, and interfaces
│   ├── infrastructure/      # Database config, OpenBao, Redis, and Celery adapters
│   ├── interfaces/          # HTTP routers, middleware, and validation layers
│   ├── main.py              # Application entrypoint
│   └── tasks.py             # Celery task definitions
├── tests/                   # Pytest suite
├── Dockerfile               # Backend Docker configuration
├── docker-compose.yml       # Production-like local stack (DB, Redis, OpenBao, App, Workers)
├── Makefile                 # Shortcuts for developer commands
└── pyproject.toml           # Poetry dependencies and metadata
```

---

## 🚀 Getting Started

### Prerequisites
Before setting up the project, ensure you have the following installed:
- [Docker & Docker Compose](https://docs.docker.com/get-docker/)
- [Python 3.12+](https://www.python.org/)
- [Poetry](https://python-poetry.org/)

---

### Option A: Running with Docker Compose (Recommended)
The quickest way to spin up the entire application stack (API app, celery worker, celery beat, PostgreSQL, Redis, OpenBao, and Mailhog) is using Docker Compose:

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd dlware
   ```

2. **Start the containers:**
   ```bash
   docker-compose up --build
   ```

3. **Verify the installation:**
   - FastAPI server: [http://localhost:8000/docs](http://localhost:8000/docs) (Swagger UI)
   - Mailhog: [http://localhost:8025](http://localhost:8025) (Email sandbox)
   - OpenBao Transit Engine: [http://localhost:8200](http://localhost:8200)

---

### Option B: Local Development Setup (Manual)

If you wish to run the app outside of Docker containers:

1. **Install dependencies:**
   Make sure you have Poetry installed, then run:
   ```bash
   make install
   ```

2. **Configure environment variables:**
   Create a `.env` file in the root directory by copying the default values:
   ```bash
   cp .env.example .env  # Update values as required
   ```

   **Key Config Reference:**
   | Variable | Description | Default |
   |---|---|---|
   | `DATABASE_URL` | PostgreSQL connection string | `postgresql+asyncpg://dlware:dlware@localhost:5432/dlware` |
   | `REDIS_URL` | Redis connection URL | `redis://localhost:6379/0` |
   | `OPENBAO_URL` | OpenBao server endpoint | `http://localhost:8200` |
   | `OPENBAO_TOKEN` | Token for OpenBao authentication | `dev-only-token` |
   | `APP_ENV` | Environment context (`development`/`production`) | `development` |
   | `AUTO_CREATE_SCHEMA`| Run `create_all` automatically on app boot | `false` |

3. **Run database migrations:**
   Apply database tables using Alembic:
   ```bash
   make migrate
   ```

4. **Start the FastAPI App:**
   - **For normal runs (expects migrated database):**
     ```bash
     make run
     ```
   - **For rapid development (enables auto-reload & auto-schema generation):**
     ```bash
     make run-dev
     ```

5. **Start the Celery worker and beat (in separate shells):**
   ```bash
   # Run background Celery worker
   poetry run celery -A src.celery_app worker --loglevel=info
   
   # Run Celery beat (for scheduled jobs/cleanups)
   poetry run celery -A src.celery_app beat --loglevel=info
   ```

---

### Running the Next.js Portal Frontend

1. Navigate to the `portal` directory:
   ```bash
   cd portal
   ```
2. Install npm packages:
   ```bash
   npm install
   ```
3. Copy local environment configurations:
   ```bash
   cp .env.local.example .env.local
   ```
4. Start the frontend web interface:
   ```bash
   npm run dev
   ```
   Open [http://localhost:3000](http://localhost:3000) to view the portal.

---

## 🛠️ Developer Workflows

This project includes a `Makefile` to simplify common development commands:

```bash
make help          # Show available commands
make install       # Install packages via Poetry
make migrate       # Run alembic upgrade head
make migrate-down  # Rollback one migration version
make migrate-new   # Create a new revision (e.g., make migrate-new MSG="add_index")
make test          # Run tests with pytest
make lint          # Run Next.js linting
make ci            # Run migrations and the test suite together
```

---

## 🧪 Testing

The pytest suite includes units and integrations for the database layer, queue system, and HTTP routers. Run the test suite locally:
```bash
make test
```

To run with coverage reports:
```bash
poetry run pytest tests/ --cov=src --cov-report=html
```

---

## 📡 API Reference Quick Guide

All APIs implement standard HTTP response codes and return JSON envelopes. Detailed docs are available at `/docs` when the app is running.

### Tenants Router (`/v1/tenants`)
- **`POST /v1/tenants/onboard`**: Onboards a new business tenant, registers details, and provisions key aliases in OpenBao. (Requires `admin` or `owner` roles).
- **`GET /v1/tenants`**: List all active business tenants.
- **`GET /v1/tenants/{tenant_id}`**: Get metadata details of a specific onboarded tenant.

### Invoices Router (`/v1/invoices`)
- **`POST /v1/invoices`**: Submits a new invoice payload.
  - **Required Header:** `Idempotency-Key` (UUID format) to prevent double-registrations.
  - **Required Header:** `Authorization` (Bearer JWT containing tenant claims).
- **`GET /v1/invoices`**: Lists paginated summaries of submitted invoices for the authorized tenant.
- **`GET /v1/invoices/search`**: Search for an invoice by doc number or IRN.
- **`GET /v1/invoices/{invoice_id}`**: Retrieves a specific invoice status.

### System Diagnostics
- **`GET /health`**: Light-weight check to verify that FastAPI is running.
- **`GET /ready`**: Deep readiness probe that tests connections to PostgreSQL, Redis, and OpenBao.
- **`GET /metrics`**: Exposes Prometheus-compatible operational performance metrics.

---

## 📄 License

This project is open-source and distributed under the [Apache License 2.0](LICENSE). Feel free to clone, modify, and host it as needed for your company or internal systems.
