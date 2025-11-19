# Codex – Webhook Service MVP Plan (Minimal Webhook Receiver)

## 1. Goal

Create an extremely lightweight webhook receiver that:
- Accepts POST webhook payloads  
- Verifies a shared secret (optional but recommended)  
- Persists the payload to SQLite  
- Runs in Docker for easy deployment  
- Lives on a small VPS for reliability  
- Handles 10–20 users without scaling concerns  

No dashboard. No `/events`. No querying.  
Only **receive + store**.

---

## 2. Tech Stack

- **FastAPI**
- **uvicorn**
- **SQLite3** (single file, persistent: `webhooks.db`)
- **Docker**
- **Deployed on**: Cheap VPS (DigitalOcean / Hetzner)

---

## 3. Endpoints (MVP)

### **POST /webhook**
- Accept raw JSON payload.
- Validate a shared secret header (e.g., `X-Webhook-Secret`).
- Store into SQLite.
- Return simple JSON:  
  `{ "ok": true }`.

### **GET /health**
- Quick self-check.  
- Returns `{ "status": "ok" }` if DB connection works.

**No `/events`. No listing. No admin API.**  
Keep the attack surface tiny.

---

## 4. Data Model (SQLite)

**Table: `events`**

- `id` – integer primary key  
- `received_at` – timestamp  
- `ip_address` – text  
- `secret_valid` – boolean  
- `payload` – text (raw JSON)

This is all you need to store webhook calls for audit and debugging.

---

## 5. Minimal Architecture

```

app/
main.py          # FastAPI entry
config.py        # secrets, env vars
db.py            # SQLite connection
webhook.py       # /webhook logic

```

---

## 6. Request Flow

1. Client hits `/webhook`.
2. Read raw payload + headers.
3. Validate secret (if used).
4. Insert event into SQLite.
5. Return `{ "ok": true }`.

No business logic. No queueing.  
Just capture events reliably.

---

## 7. Deployment (Docker + VPS)

**Files needed:**
- `Dockerfile`
- `docker-compose.yml`
- `.env`
- `requirements.txt`
- `AGENTS.md`

**Steps:**
1. Create VPS (1 vCPU, 1GB RAM is fine).  
2. Install Docker + docker-compose.  
3. Pull repo.  
4. Set `.env`:  
```

WEBHOOK_SECRET=...
DATABASE_PATH=/data/webhooks.db

```
5. `docker compose up -d`  
6. Use Caddy/NGINX for HTTPS.  
7. Provide webhook URL to clients.

For local development (without Docker), create and activate a `.venv`, install `requirements.txt`, and run:

- `uvicorn app.main:app --reload`

---

## 8. Ops & Maintenance

- Log everything to stdout (Docker captures).
- Backup SQLite daily (simple cron).
- Monitor with UptimeRobot hitting `/health`.

---

## 9. MVP TODO List

1. Scaffold FastAPI app.  
2. Add SQLite file + table creation.  
3. Implement `/webhook`.  
4. Implement `/health`.  
5. Dockerize.  
6. Deploy to VPS.  
7. Test with sample webhook sender.

---

## Final Note
This is the **bare-minimum, production-capable** webhook receiver.  
Small, reliable, cheap, and fully aligns with your “no over-engineering” requirement.
