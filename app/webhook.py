from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException, Request, status

from .config import get_settings
from .db import get_db

router = APIRouter()


@router.post("/webhook")
async def receive_webhook(
    request: Request,
    x_webhook_secret: Annotated[str | None, Header(alias="X-Webhook-Secret")] = None,
    conn=Depends(get_db),
):
    settings = get_settings()
    raw_body = await request.body()

    try:
        parsed = json.loads(raw_body.decode("utf-8") or "{}")
    except json.JSONDecodeError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid JSON payload"
        )

    secret_configured = bool(settings.webhook_secret)
    secret_valid = True

    if secret_configured:
        if not x_webhook_secret or x_webhook_secret != settings.webhook_secret:
            secret_valid = False

    ip_address = request.client.host if request.client else None
    received_at = datetime.now(timezone.utc).isoformat()

    conn.execute(
        """
        INSERT INTO events (received_at, ip_address, secret_valid, payload)
        VALUES (?, ?, ?, ?)
        """,
        (received_at, ip_address, 1 if secret_valid else 0, json.dumps(parsed)),
    )

    if secret_configured and not secret_valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid webhook secret"
        )

    return {"ok": True}


