# Codex Webhook Receiver

Minimal, production-ready webhook receiver that only **accepts and stores** webhook events.

- Tech: FastAPI, Uvicorn, SQLite (`webhooks.db`)
- Endpoints: `POST /webhook`, `GET /health`
- Storage: Single SQLite file (no dashboards or query APIs)

---

## 1. Local Development (.venv)

From the repo root:

1. Create and activate a virtualenv:
   - `python -m venv .venv`
   - `source .venv/bin/activate` (Windows: `.\.venv\Scripts\activate`)
2. Install dependencies:
   - `pip install -r requirements.txt`
3. (Optional) Set environment variables:
   - `export WEBHOOK_SECRET=change-me`
   - `export DATABASE_PATH=./data/webhooks.db`  # default
4. Run the server:
   - `uvicorn app.main:app --reload`

The app listens on `http://127.0.0.1:8000`.

---

## 2. API Endpoints

- `GET /health`  
  - Checks DB connectivity.  
  - Response on success:  
    - `{"status": "ok"}`

- `POST /webhook`  
  - Accepts JSON payloads and stores them into the `events` table.  
  - Optionally validates a shared secret header:
    - Header name: `X-Webhook-Secret`
    - Env var: `WEBHOOK_SECRET`
  - Response on success:  
    - `{"ok": true}`
  - If a secret is configured and invalid/missing: HTTP `401`.

**Example (no secret):**

```bash
curl -X POST http://127.0.0.1:8000/webhook \
  -H "Content-Type: application/json" \
  -d '{"hello":"world"}'
```

**Example (with secret):**

```bash
curl -X POST http://127.0.0.1:8000/webhook \
  -H "Content-Type: application/json" \
  -H "X-Webhook-Secret: change-me" \
  -d '{"test":123}'
```

---

## 3. Data Storage

SQLite database:

- Default local path: `data/webhooks.db`
- Docker default path: `/data/webhooks.db` (via `DATABASE_PATH` env var)

Single table `events`:

- `id` – integer primary key
- `received_at` – timestamp (UTC, ISO string)
- `ip_address` – text
- `secret_valid` – boolean stored as `0`/`1`
- `payload` – raw JSON string

Inspect locally with `sqlite3`:

```bash
sqlite3 data/webhooks.db
sqlite> .tables
sqlite> SELECT id, received_at, ip_address, secret_valid, payload
        FROM events ORDER BY id DESC LIMIT 10;
```

---

## 4. Docker / Production Setup

This repo includes a `Dockerfile` and `docker-compose.yml` for running on a small VPS.

**Environment file**

1. Copy example env:
   - `cp .env.example .env`
2. Edit `.env`:
   - `WEBHOOK_SECRET=your-long-random-secret`
   - `DATABASE_PATH=/data/webhooks.db`

**docker-compose**

From the repo root on your VPS:

```bash
docker compose up -d
```

This will:

- Build the image from `Dockerfile`.
- Run the app as `webhook` service.
- Mount `./data` on the host to `/data` in the container.
- Expose port `8000` (mapped as `8000:8000`).

You can now reach the service as `http://YOUR_VPS_IP:8000`.

In production, you usually:

- Put Caddy or NGINX in front for TLS (e.g. `https://webhooks.yourdomain.com` → `http://webhook:8000`).
- Configure your third-party services to send webhooks to:
  - `https://webhooks.yourdomain.com/webhook`

---

## 5. Operations & Maintenance

- Logs:  
  - App logs go to stdout; capture via Docker logging or your VPS journal.
- Backups:  
  - Periodically back up `data/webhooks.db` (e.g. cron + `rsync`/`scp`/object storage).
- Monitoring:  
  - Use an uptime checker hitting `/health`.

This service is intentionally minimal: **no dashboards, no listing APIs**—only receive and store webhook events reliably.

