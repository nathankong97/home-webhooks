# AGENTS – Codex Webhook Service

This repository is for a **minimal, production-capable webhook receiver**. Keep everything small, reliable, and free of over-engineering.

## Scope and Goals
- Only handle **receiving and storing** webhook events.
- No dashboards, admin APIs, or event listing.
- Keep the HTTP surface minimal: `/webhook` and `/health` only.

## Tech and Structure
- Use **FastAPI** with **uvicorn**.
- Use a single-file **SQLite** database for persistence.
- Follow this structure for app code:
  - `app/main.py` – FastAPI entrypoint.
  - `app/config.py` – configuration, env vars, secrets.
  - `app/db.py` – SQLite connection and table creation.
  - `app/webhook.py` – `/webhook` endpoint logic.

## Behavior
- `/webhook`:
  - Accept raw JSON payloads via POST.
  - Validate a shared secret or HMAC header (e.g. `X-Webhook-Secret`) when configured.
  - Record each event in SQLite with:
    - `id`
    - `received_at`
    - `ip_address`
    - `secret_valid`
    - `payload` (raw JSON text).
  - Respond with `{ "ok": true }` on success.
- `/health`:
  - Perform a lightweight DB connectivity check.
  - Respond with `{ "status": "ok" }`.

## Operational Guidelines
- Write code to be **Docker-friendly**:
  - Include `Dockerfile`, `docker-compose.yml`, and `.env` usage.
  - Expect env vars like `WEBHOOK_SECRET` and `DATABASE_PATH` (e.g. `/data/webhooks.db`).
- Log to **stdout**; rely on container logs.
- Assume deployment to a small VPS (e.g. 1 vCPU, 1GB RAM).
- Minimize dependencies; do not introduce extra services or queues.

## Non-Goals
- Do not add:
  - Query APIs or event listing.
  - Background workers or job queues.
  - User management or auth flows beyond the shared secret.
- Prefer simple, explicit code over abstractions and generic frameworks.

