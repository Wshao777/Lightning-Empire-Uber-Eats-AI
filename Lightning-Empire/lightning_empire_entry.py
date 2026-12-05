"""Lightning Empire Python 入口與關門收尾模組（lightning_empire_entry.py）

所屬倉庫：https://github.com/Wshao777/Lightning-Empire-Uber-Eats-AI
唯一運作分支：Lightning-Empire
正式管理人：徐志曆（Wshao777）
標準 AI 角色命名：Gemini_2.5、OPER AI、APL（API Permission Lock）

核心原則：
1. 僅作為唯一分支 Lightning-Empire 的安全入口與收尾控制，不與其他私有核心庫跨界寫入。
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

    def __init__(self, base_dir: Path | None = None) -> None:
        self.base_dir = base_dir or Path(__file__).resolve().parent
        self.state = StudioSessionState()
        self._is_closed = False

    def _load_gemini_2_5_module(self) -> Any | None:
        """載入同目錄下的 Gemini_2.5.py 模組。"""
        module_path = self.base_dir / "Gemini_2.5.py"
        if not module_path.exists():
            return None

        spec = importlib.util.spec_from_file_location("gemini_2_5_mod", module_path)
        if spec is None or spec.loader is None:
            return None

        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def verify_guardrails(self) -> None:
        """檢查分支、模型命名與 APL 安全邊界。"""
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
            "Guardrails verified: single-branch, Gemini_2.5, APL locked."
        )

    def check_gemini_2_5_route_map_status(
        self,
        candidate_payload: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """呼叫 Gemini_2.5.py 淨化輸入並產出安全路線圖狀態快照。"""
        spec_path = self.base_dir / "SATELLITE" / "GEMINI_2_5_ROUTE_MAP.md"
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
        apl_spec_exists = (self.base_dir / "API" / "APL_DISPATCH_LOCK.md").exists()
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
        """啟動入口並檢視核心文件是否存在。"""
        self.verify_guardrails()
        expected_files = [
            "README.md",
            "ARCHITECTURE.md",
            "LEGAL/NON_PARTNER_DECLARATION.md",
            "DOCS_MD/CLOUD_MONITORING_CHECKLIST.md",
            "API/APL_DISPATCH_LOCK.md",
        ]
        missing = [
            rel for rel in expected_files if not (self.base_dir / rel).exists()
        ]
        if missing:
            self.state.notes.append(
                f"Pending docs check (not blocking): {', '.join(missing)}"
            )
        else:
            self.state.notes.append("All core governance & monitoring docs present.")

        print(
            f"[OPEN] Lightning Empire 入口已啟動 | 分支: {self.state.active_branch} | 模型: {self.state.model_role}"
        )
        print(
            "[OPEN] APL 權限鎖定已啟用；司機本機安全定位維持隔離（不寫入雲端日誌或外部介面）。"
        )

    def close_studio(self, reason: str = "正常關門收尾") -> Path:
        """執行關門工作室收尾：封存去識別化狀態摘要並標記 CLOSED。"""
        if self._is_closed:
            return self.base_dir / ".studio_last_session.json"

        self._is_closed = True
        self.state.closed_at = datetime.now(timezone.utc).isoformat()
        self.state.status = "CLOSED"
        self.state.notes.append(f"Studio closed: {reason}")

        summary_path = self.base_dir / ".studio_last_session.json"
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

        # 呼叫 Gemini_2.5.py 進行輸入淨化與安全路線圖狀態檢查
        studio.check_gemini_2_5_route_map_status(
            candidate_payload={
                "safety_state": "CAUTION_TRAFFIC_OR_WEATHER",
                "grid_zone": "PUBLIC_GRID_ZONE_A",
                "latitude": 24.1627,
                "longitude": 120.6452,
            }
        )

        # 呼叫雷達派單 APL 權限檢查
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

"""Lightning Empire Python 入口與關門收尾模組（lightning_empire_entry.py）

所屬倉庫：https://github.com/Wshao777/Lightning-Empire-Uber-Eats-AI
唯一運作分支：Lightning-Empire
正式管理人：徐志曆（Wshao777）
標準 AI 角色命名：Gemini_2.5、OPER AI、APL（API Permission Lock）

核心原則：
1. 僅作為唯一分支 Lightning-Empire 的安全入口與收尾控制，不與其他私有核心庫跨界寫入。
2. 嚴禁儲存、列印或外傳司機本機加密安全座標或個人識別資訊。
3. Uber Eats 為非合作外部平台，無權讀取本機安全資料；Gemini_2.5 為預定技術角色，不代表官方合作。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import signal
import sys
from typing import Any


EXPECTED_BRANCH = "Lightning-Empire"
STANDARD_MODEL_NAME = "Gemini_2.5"
FORBIDDEN_MODEL_ALIASES = ("Gemini2.5", "Gmail_2.5", "Gmail2.5")


@dataclass
class StudioSessionState:
    """記錄單次工作室／入口執行狀態（僅限去識別化摘要）。"""

    repo_url: str = "https://github.com/Wshao777/Lightning-Empire-Uber-Eats-AI"
    active_branch: str = EXPECTED_BRANCH
    model_role: str = STANDARD_MODEL_NAME
    apl_locked: bool = True
    driver_location_isolated: bool = True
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
            "model_role": self.model_role,
            "apl_locked": self.apl_locked,
            "driver_location_isolated": self.driver_location_isolated,
            "started_at": self.started_at,
            "closed_at": self.closed_at,
            "status": self.status,
            "notes": self.notes,
        }


class LightningEmpireStudio:
    """Lightning Empire 入口控制器，負責開門檢查與關門收尾。"""

    def __init__(self, base_dir: Path | None = None) -> None:
        self.base_dir = base_dir or Path(__file__).resolve().parent
        self.state = StudioSessionState()
        self._is_closed = False

    def verify_guardrails(self) -> None:
        """檢查分支、模型命名與 APL 安全邊界。"""
        env_branch = os.environ.get("LIGHTNING_EMPIRE_BRANCH", EXPECTED_BRANCH).strip()
        if env_branch != EXPECTED_BRANCH:
            raise ValueError(
                f"分支邊界錯誤：目前僅允許 {EXPECTED_BRANCH}，收到 {env_branch!r}"
            )

        configured_model = os.environ.get(
            "LIGHTNING_MODEL_ROLE", STANDARD_MODEL_NAME
        ).strip()
        if configured_model in FORBIDDEN_MODEL_ALIASES or configured_model != STANDARD_MODEL_NAME:
            raise ValueError(
                f"模型命名不合規：必須使用 {STANDARD_MODEL_NAME}，收到 {configured_model!r}"
            )

        self.state.active_branch = env_branch
        self.state.model_role = configured_model
        self.state.apl_locked = True
        self.state.driver_location_isolated = True
        self.state.notes.append("Guardrails verified: single-branch, Gemini_2.5, APL locked.")

    def open_studio(self) -> None:
        """啟動入口並檢視核心文件是否存在。"""
        self.verify_guardrails()
        expected_files = [
            "README.md",
            "ARCHITECTURE.md",
            "LEGAL/NON_PARTNER_DECLARATION.md",
            "DOCS_MD/CLOUD_MONITORING_CHECKLIST.md",
            "API/APL_DISPATCH_LOCK.md",
        ]
        missing = [
            rel for rel in expected_files if not (self.base_dir / rel).exists()
        ]
        if missing:
            self.state.notes.append(f"Pending docs check (not blocking): {', '.join(missing)}")
        else:
            self.state.notes.append("All core governance & monitoring docs present.")

        print(f"[OPEN] Lightning Empire 入口已啟動 | 分支: {self.state.active_branch} | 模型: {self.state.model_role}")
        print("[OPEN] APL 權限鎖定已啟用；司機本機安全定位維持隔離（不寫入雲端日誌或外部介面）。")

    def close_studio(self, reason: str = "正常關門收尾") -> Path:
        """執行關門工作室收尾：封存去識別化狀態摘要並標記 CLOSED。"""
        if self._is_closed:
            return self.base_dir / ".studio_last_session.json"

        self._is_closed = True
        self.state.closed_at = datetime.now(timezone.utc).isoformat()
        self.state.status = "CLOSED"
        self.state.notes.append(f"Studio closed: {reason}")

        summary_path = self.base_dir / ".studio_last_session.json"
        summary_path.write_text(
            json.dumps(self.state.to_dict(), ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print(f"[CLOSE] 工作室已關門（{reason}）。去識別化收尾紀錄已寫入: {summary_path.name}")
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
        # 入口預設完成檢核後即安全關門收尾；若需常駐可在此接入受控迴圈
        studio.close_studio(reason="入口檢核完成，執行關門工作室")
        return 0
    except Exception as exc:
        studio.close_studio(reason=f"例外觸發關門保護: {exc}")
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
