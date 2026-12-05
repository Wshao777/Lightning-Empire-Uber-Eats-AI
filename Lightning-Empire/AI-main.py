"""Lightning Empire 系統入口與關門收尾模組（Lightning-Empire/AI-main.py）

所屬倉庫：https://github.com/Wshao777/Lightning-Empire-Uber-Eats-AI
唯一運作分支：Lightning-Empire（AI-main.py 僅為入口腳本，非主權分支）
正式管理人：徐志曆（Wshao777）
標準 AI 角色命名：Gemini_2.5、OPER AI、APL（API Permission Lock）

核心原則：
1. 僅作為唯一分支 Lightning-Empire 的入口與收尾控制，不與其他私有核心庫跨界寫入。
2. 嚴禁儲存、列印或外傳司機本機加密安全座標或個人識別資訊。
3. Uber Eats 為非合作外部平台，無權讀取本機安全資料；Gemini_2.5 為預定技術角色，不代表官方合作。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
import importlib.util
import json
import os
from pathlib import Path
import signal
import sys
from typing import Any


EXPECTED_BRANCH = "Lightning-Empire"
ENTRY_SCRIPT_REL_PATH = "Lightning-Empire/AI-main.py"
STANDARD_MODEL_NAME = "Gemini_2.5"
FORBIDDEN_MODEL_ALIASES = ("Gemini2.5", "Gmail_2.5", "Gmail2.5")
DEFAULT_FORBIDDEN_KEYS = frozenset(
    {
        "raw_gps",
        "gps",
        "lat",
        "lng",
        "latitude",
        "longitude",
        "driver_id",
        "phone",
        "email",
    }
)


@dataclass
class StudioSessionState:
    """記錄單次工作室／入口執行狀態（僅限去識別化摘要）。"""

    repo_url: str = "https://github.com/Wshao777/Lightning-Empire-Uber-Eats-AI"
    active_branch: str = EXPECTED_BRANCH
    entry_script: str = ENTRY_SCRIPT_REL_PATH
    model_role: str = STANDARD_MODEL_NAME
    apl_locked: bool = True
    driver_location_isolated: bool = True
    route_map_status: str = "UNCHECKED"
    route_snapshot: dict[str, Any] = field(default_factory=dict)
    radar_dispatch_permission: str = "DENY_BY_DEFAULT"
    started_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    closed_at: str | None = None
    status: str = "RUNNING"
    notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "repo_url": self.repo_url,
            "active_branch": self.active_branch,
            "entry_script": self.entry_script,
            "model_role": self.model_role,
            "apl_locked": self.apl_locked,
            "driver_location_isolated": self.driver_location_isolated,
            "route_map_status": self.route_map_status,
            "route_snapshot": self.route_snapshot,
            "radar_dispatch_permission": self.radar_dispatch_permission,
            "started_at": self.started_at,
            "closed_at": self.closed_at,
            "status": self.status,
            "notes": self.notes,
        }


class LightningEmpireStudio:
    """Lightning Empire 入口控制器，負責開門檢查、模組狀態檢核與關門收尾。"""

    def __init__(self, repo_root: Path | None = None) -> None:
        # AI-main.py 位於 <repo_root>/Lightning-Empire/AI-main.py，故預設往上一層定位專案根目錄
        script_path = Path(__file__).resolve()
        default_root = (
            script_path.parent.parent
            if script_path.parent.name == EXPECTED_BRANCH
            else script_path.parent
        )
        self.repo_root = repo_root or default_root
        self.state = StudioSessionState()
        self._is_closed = False

    def _find_gemini_2_5_module_path(self) -> Path | None:
        """尋找 Gemini_2.5.py（優先查專案根目錄，其次查同層目錄）。"""
        candidates = [
            self.repo_root / "Gemini_2.5.py",
            Path(__file__).resolve().parent / "Gemini_2.5.py",
        ]
        for path in candidates:
            if path.exists():
                return path
        return None

    def _load_gemini_2_5_module(self) -> Any | None:
        """動態載入 Gemini_2.5.py 模組。"""
        module_path = self._find_gemini_2_5_module_path()
        if module_path is None:
            return None

        spec = importlib.util.spec_from_file_location("gemini_2_5_mod", module_path)
        if spec is None or spec.loader is None:
            return None

        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def verify_guardrails(self) -> None:
        """檢查唯一分支、入口定位與模型命名邊界。"""
        env_branch = os.environ.get("LIGHTNING_EMPIRE_BRANCH", EXPECTED_BRANCH).strip()
        if env_branch != EXPECTED_BRANCH:
            raise ValueError(
                f"分支邊界錯誤：目前僅允許 {EXPECTED_BRANCH}，收到 {env_branch!r}"
            )

        configured_model = os.environ.get(
            "LIGHTNING_MODEL_ROLE", STANDARD_MODEL_NAME
        ).strip()
        if (
            configured_model in FORBIDDEN_MODEL_ALIASES
            or configured_model != STANDARD_MODEL_NAME
        ):
            raise ValueError(
                f"模型命名不合規：必須使用 {STANDARD_MODEL_NAME}，收到 {configured_model!r}"
            )

        self.state.active_branch = env_branch
        self.state.model_role = configured_model
        self.state.apl_locked = True
        self.state.driver_location_isolated = True
        self.state.notes.append(
            f"Guardrails verified via {ENTRY_SCRIPT_REL_PATH}: branch={EXPECTED_BRANCH}, model={STANDARD_MODEL_NAME}, APL locked."
        )

    def check_gemini_2_5_route_map_status(
        self,
        candidate_payload: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """呼叫 Gemini_2.5.py 淨化輸入並產出安全路線圖狀態快照。"""
        spec_path = self.repo_root / "SATELLITE" / "GEMINI_2_5_ROUTE_MAP.md"
        spec_exists = spec_path.exists()
        raw_input = candidate_payload or {
            "safety_state": "SAFE_CLEAR",
            "grid_zone": "PUBLIC_GRID_DEFAULT",
        }

        gemini_mod = self._load_gemini_2_5_module()
        if gemini_mod is not None and hasattr(gemini_mod, "sanitize_telemetry_payload"):
            sanitized = gemini_mod.sanitize_telemetry_payload(raw_input)
        else:
            sanitized = {
                k: v
                for k, v in raw_input.items()
                if k.lower() not in DEFAULT_FORBIDDEN_KEYS
            }

        safety_state = str(sanitized.get("safety_state", "SAFE_CLEAR"))
        grid_zone = str(sanitized.get("grid_zone", "PUBLIC_GRID_DEFAULT"))

        if gemini_mod is not None and hasattr(gemini_mod, "evaluate_route_safety"):
            snapshot_obj = gemini_mod.evaluate_route_safety(
                safety_state=safety_state,
                grid_zone=grid_zone,
                branch=self.state.active_branch,
            )
            snapshot_dict = snapshot_obj.to_dict()
            engine_source = "Gemini_2.5.py"
        else:
            snapshot_dict = {
                "model_name": STANDARD_MODEL_NAME,
                "branch": self.state.active_branch,
                "safety_state": safety_state,
                "grid_zone": grid_zone,
                "local_gps_isolated": True,
            }
            engine_source = "fallback_inline"

        status_code = (
            "READY_LOCAL_ISOLATED" if spec_exists else "READY_NO_SPEC_FILE"
        )
        self.state.route_map_status = status_code
        self.state.route_snapshot = snapshot_dict
        self.state.notes.append(
            f"Gemini_2.5 route map check via {engine_source} -> {status_code} ({snapshot_dict['safety_state']} @ {snapshot_dict['grid_zone']})"
        )

        result = {
            "module": STANDARD_MODEL_NAME,
            "engine_source": engine_source,
            "spec_file": "SATELLITE/GEMINI_2_5_ROUTE_MAP.md",
            "spec_exists": spec_exists,
            "sanitized_keys": sorted(sanitized.keys()),
            "snapshot": snapshot_dict,
            "status": status_code,
        }
        print(
            f"[ROUTE_MAP] {STANDARD_MODEL_NAME}（{engine_source}）狀態: {status_code} | 安全狀態: {snapshot_dict['safety_state']} | 網格: {snapshot_dict['grid_zone']}"
        )
        return result

    def check_radar_dispatch_permission(
        self,
        requester: str = "OPER_AI_GOVERNANCE",
        scope: str = "grid_zone_summary_only",
        includes_raw_driver_gps: bool = False,
    ) -> dict[str, Any]:
        """依 APL（API Permission Lock）檢查雷達派單存取權限。"""
        apl_spec_exists = (self.repo_root / "API" / "APL_DISPATCH_LOCK.md").exists()
        allowed_requesters = {"OPER_AI_GOVERNANCE", "Wshao777"}

        permitted = (
            self.state.apl_locked
            and requester in allowed_requesters
            and scope == "grid_zone_summary_only"
            and not includes_raw_driver_gps
        )
        decision = "ALLOW_GRID_ONLY" if permitted else "DENY_BY_APL"

        self.state.radar_dispatch_permission = decision
        self.state.notes.append(
            f"Radar dispatch APL check -> {decision} (requester={requester}, scope={scope}, apl_spec={apl_spec_exists})"
        )
        result = {
            "module": "RADAR_DISPATCH",
            "requester": requester,
            "scope": scope,
            "apl_spec_exists": apl_spec_exists,
            "permitted": permitted,
            "decision": decision,
        }
        print(
            f"[RADAR_APL] 雷達派單權限檢查: {decision}（來源: {requester}，範圍: {scope}）"
        )
        return result

    def open_studio(self) -> None:
        """透過 AI-main.py 入口啟動檢核。"""
        self.verify_guardrails()
        expected_files = [
            "README.md",
            "ARCHITECTURE.md",
            "LEGAL/NON_PARTNER_DECLARATION.md",
            "DOCS_MD/CLOUD_MONITORING_CHECKLIST.md",
            "API/APL_DISPATCH_LOCK.md",
        ]
        missing = [
            rel for rel in expected_files if not (self.repo_root / rel).exists()
        ]
        if missing:
            self.state.notes.append(
                f"Pending docs check (not blocking): {', '.join(missing)}"
            )
        else:
            self.state.notes.append("All core governance & monitoring docs present.")

        print(
            f"[OPEN] 入口 {ENTRY_SCRIPT_REL_PATH} 已啟動 | 分支: {self.state.active_branch} | 模型: {self.state.model_role}"
        )
        print(
            "[OPEN] APL 權限鎖定已啟用；司機本機安全定位維持隔離（不寫入雲端日誌或外部介面）。"
        )

    def close_studio(self, reason: str = "正常關門收尾") -> Path:
        """執行關門工作室收尾：封存去識別化狀態摘要並標記 CLOSED。"""
        summary_path = self.repo_root / ".studio_last_session.json"
        if self._is_closed:
            return summary_path

        self._is_closed = True
        self.state.closed_at = datetime.now(timezone.utc).isoformat()
        self.state.status = "CLOSED"
        self.state.notes.append(f"Studio closed: {reason}")

        summary_path.write_text(
            json.dumps(self.state.to_dict(), ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print(
            f"[CLOSE] 工作室已關門（{reason}）。去識別化收尾紀錄已寫入: {summary_path.name}"
        )
        return summary_path


def main() -> int:
    studio = LightningEmpireStudio()

    def _handle_signal(signum: int, _frame: Any) -> None:
        studio.close_studio(reason=f"收到中斷訊號 ({signum})，執行安全關門")
        sys.exit(0)

    signal.signal(signal.SIGINT, _handle_signal)
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, _handle_signal)

    try:
        studio.open_studio()

        studio.check_gemini_2_5_route_map_status(
            candidate_payload={
                "safety_state": "CAUTION_TRAFFIC_OR_WEATHER",
                "grid_zone": "PUBLIC_GRID_ZONE_A",
                "latitude": 24.1627,
                "longitude": 120.6452,
            }
        )

        studio.check_radar_dispatch_permission(
            requester="OPER_AI_GOVERNANCE",
            scope="grid_zone_summary_only",
            includes_raw_driver_gps=False,
        )

        studio.close_studio(reason="入口與模組檢核完成，執行關門工作室")
        return 0
    except Exception as exc:
        studio.close_studio(reason=f"例外觸發關門保護: {exc}")
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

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
