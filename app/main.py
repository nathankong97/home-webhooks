from __future__ import annotations

from fastapi import Depends, FastAPI, HTTPException, status

from .db import get_db, init_db
from .webhook import router as webhook_router


app = FastAPI(title="Codex Webhook Receiver")


@app.on_event("startup")
def startup_event() -> None:
    init_db()


@app.get("/health")
def health_check(conn=Depends(get_db)):
    try:
        conn.execute("SELECT 1")
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database unavailable",
        ) from exc

    return {"status": "ok"}


app.include_router(webhook_router)


