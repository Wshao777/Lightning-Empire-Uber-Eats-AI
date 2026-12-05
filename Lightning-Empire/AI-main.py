"""Lightning Empire Python entry point.

Private/local-first studio shell. This is a proposal gateway only:
it does not connect to Uber Eats or execute real orders/dispatches.
"""
from __future__ import annotations

import os
import secrets
import time
from collections import deque
from typing import Any

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

APP_NAME = "Lightning Empire｜關門工作室"
APP_VERSION = "0.1.0"
CLIENT_TOKEN = os.getenv("APL_CLIENT_TOKEN", "")
ADMIN_TOKEN = os.getenv("APL_ADMIN_TOKEN", "")
ALLOWED_TASK_TYPES = {"news_summary", "regional_status", "route_safety_summary", "dispatch_proposal"}
FORBIDDEN_KEYS = {
    "gps", "latitude", "longitude", "lat", "lon", "lng",
    "driver_id", "driverid", "phone", "email", "address",
    "precise_location", "exact_location", "coordinates",
}

app = FastAPI(title=APP_NAME, version=APP_VERSION)
_proposals: deque[dict[str, Any]] = deque(maxlen=200)


class TaskProposal(BaseModel):
    task_type: str
    source: str = Field(min_length=1, max_length=80)
    summary: str = Field(min_length=1, max_length=1000)
    payload: dict[str, Any] = Field(default_factory=dict)


def _require_token(provided: str | None, expected: str, label: str) -> None:
    if not expected:
        raise HTTPException(status_code=503, detail=f"{label} token is not configured")
    if not provided or not secrets.compare_digest(provided, expected):
        raise HTTPException(status_code=401, detail="Unauthorized")


def _reject_private_fields(value: Any, path: str = "payload") -> None:
    if isinstance(value, dict):
        for key, child in value.items():
            normalized = str(key).strip().lower()
            if normalized in FORBIDDEN_KEYS:
                raise HTTPException(status_code=400, detail=f"Forbidden private field: {path}.{key}")
            _reject_private_fields(child, f"{path}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            _reject_private_fields(child, f"{path}[{index}]")


@app.get("/", response_class=HTMLResponse)
def home() -> str:
    return """<!doctype html><html lang="zh-Hant"><meta charset="utf-8">
<title>Lightning Empire</title>
<body style="font-family:system-ui;max-width:760px;margin:48px auto;padding:0 20px">
<h1>Lightning Empire｜關門工作室</h1>
<p>私人、本機優先的 Python 入口。</p>
<p>狀態：入口已載入；外部 AI 接入預設關閉。</p>
<p><a href="/docs">本機 API 文件</a> · <a href="/health">健康檢查</a></p>
<hr><small>僅供開發測試；不是 Uber Eats 官方系統，也不會執行真實派單。</small>
</body></html>"""


@app.get("/health")
def health() -> dict[str, Any]:
    return {"ok": True, "app": APP_NAME, "version": APP_VERSION, "mode": "local_private", "dispatch": "simulation_only"}


@app.get("/api/status")
def status() -> dict[str, Any]:
    return {
        "app": APP_NAME,
        "version": APP_VERSION,
        "apl": "deny_by_default",
        "external_ai": "disabled_until_token_configured",
        "pending_proposals": len(_proposals),
        "real_dispatch": False,
    }


@app.post("/api/ai/submit", status_code=202)
def submit_task(
    proposal: TaskProposal,
    authorization: str | None = Header(default=None),
) -> dict[str, Any]:
    _require_token(authorization.removeprefix("Bearer ").strip() if authorization else None, CLIENT_TOKEN, "APL_CLIENT_TOKEN")
    if proposal.task_type not in ALLOWED_TASK_TYPES:
        raise HTTPException(status_code=400, detail="Unsupported task_type")
    _reject_private_fields(proposal.payload)
    item = {
        "id": secrets.token_urlsafe(12),
        "task_type": proposal.task_type,
        "source": proposal.source,
        "summary": proposal.summary,
        "payload": proposal.payload,
        "status": "pending_human_approval",
        "created_at": int(time.time()),
    }
    _proposals.append(item)
    return {"accepted": True, "proposal": item, "note": "Proposal only; no real dispatch performed."}


@app.get("/api/ai/proposals")
def list_proposals(authorization: str | None = Header(default=None)) -> dict[str, Any]:
    _require_token(authorization.removeprefix("Bearer ").strip() if authorization else None, CLIENT_TOKEN, "APL_CLIENT_TOKEN")
    return {"items": list(_proposals)}


@app.post("/api/ai/proposals/{proposal_id}/approve")
def approve_proposal(proposal_id: str, authorization: str | None = Header(default=None)) -> dict[str, Any]:
    _require_token(authorization.removeprefix("Bearer ").strip() if authorization else None, ADMIN_TOKEN, "APL_ADMIN_TOKEN")
    for item in _proposals:
        if item["id"] == proposal_id:
            if item["status"] != "pending_human_approval":
                raise HTTPException(status_code=409, detail="Proposal is not pending")
            item["status"] = "approved_for_manual_review"
            return {"approved": True, "proposal": item, "note": "Approved for manual review only; not dispatched."}
    raise HTTPException(status_code=404, detail="Proposal not found")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=int(os.getenv("PORT", "8080")))
