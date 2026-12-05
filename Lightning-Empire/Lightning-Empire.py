"""Lightning Empire 系統入口與關門收尾模組（Lightning-Empire/AI-main.py）

所屬倉庫：https://github.com/Wshao777/Lightning-Empire-Uber-Eats-AI
唯一運作分支：Lightning-Empire（AI-main.py 僅為入口腳本，非主權分支）
正式管理人：徐志曆（Wshao777）
標準 AI 角色命名：Gemini_2.5、OPER AI、APL（API Permission Lock）

核心原則：
1. 僅作為唯一分支 Lightning-Empire 的入口與收尾控制，不與其他私有核心庫跨界寫入。
2. 嚴禁儲存、列印或外傳司機本機加密安全座標或個人識別資訊。
3. 廣告派單僅限單一平台規則檢核，嚴禁熊貓平台（foodpanda），抓到違規者立即列入黑名單。
4. Uber Eats 為非合作外部平台，無權讀取本機安全資料；Gemini_2.5 為預定技術角色，不代表官方合作。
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
ALLOWED_SINGLE_PLATFORM = "UBER_EATS_AD_DISPATCH"
BLOCKED_PLATFORM_ALIASES = frozenset(
    {
        "FOODPANDA",
        "PANDA",
        "熊貓",
        "熊貓平台",
        "FOOD_PANDA",
    }
)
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
    single_platform_policy: str = ALLOWED_SINGLE_PLATFORM
    ad_dispatch_status: str = "PENDING"
    blacklist_entries: list[dict[str, str]] = field(default_factory=list)
    json_config_status: str = "UNCHECKED"
    json_config_summary: dict[str, Any] = field(default_factory=dict)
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
            "single_platform_policy": self.single_platform_policy,
            "ad_dispatch_status": self.ad_dispatch_status,
            "blacklist_entries": self.blacklist_entries,
            "json_config_status": self.json_config_status,
            "json_config_summary": self.json_config_summary,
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
        script_path = Path(__file__).resolve()
        default_root = (
            script_path.parent.parent
            if script_path.parent.name == EXPECTED_BRANCH
            else script_path.parent
        )
        self.repo_root = repo_root or default_root
        self.state = StudioSessionState()
        self._is_closed = False

    def _find_repo_file(self, filename: str) -> Path | None:
        """優先在專案根目錄尋找設定／模組檔，其次查同層目錄。"""
        candidates = [
            self.repo_root / filename,
            Path(__file__).resolve().parent / filename,
        ]
        for path in candidates:
            if path.exists():
                return path
        return None

    def _load_gemini_2_5_module(self) -> Any | None:
        """動態載入 Gemini_2.5.py 模組。"""
        module_path = self._find_repo_file("Gemini_2.5.py")
        if module_path is None:
            return None

        spec = importlib.util.spec_from_file_location("gemini_2_5_mod", module_path)
        if spec is None or spec.loader is None:
            return None

        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def record_blacklist(self, actor_tag: str, reason: str) -> None:
        """將抓到的違規來源加入去識別化黑名單紀錄。"""
        safe_actor = actor_tag.strip() or "UNKNOWN_VIOLATOR"
        entry = {
            "actor_tag": safe_actor,
            "reason": reason,
            "recorded_at": datetime.now(timezone.utc).isoformat(),
        }
        self.state.blacklist_entries.append(entry)
        self.state.notes.append(f"BLACKLISTED [{safe_actor}]: {reason}")
        print(f"[BLACKLIST] 已列入黑名單 -> 對象代號: {safe_actor} | 原因: {reason}")

    def evaluate_uber_eats_ad_dispatch(
        self,
        target_platform: str,
        channel_tag: str = "FB_PUBLIC_CHANNEL",
        actor_tag: str = "DISPATCH_WORKER_01",
    ) -> dict[str, Any]:
        """檢核 Uber Eats 廣告派單單一平台規則：禁熊貓平台、抓到即黑名單。"""
        normalized_platform = target_platform.strip().upper().replace(" ", "_")

        if normalized_platform in BLOCKED_PLATFORM_ALIASES or "PANDA" in normalized_platform or "熊貓" in target_platform:
            reason = f"偵測到禁止之熊貓平台（收到: {target_platform!r}），違反單一平台限制"
            self.record_blacklist(actor_tag=actor_tag, reason=reason)
            self.state.ad_dispatch_status = "BLOCKED_PANDA_BLACKLISTED"
            result = {
                "allowed": False,
                "platform": target_platform,
                "channel_tag": channel_tag,
                "status": self.state.ad_dispatch_status,
                "reason": reason,
            }
            print(f"[AD_DISPATCH] 阻擋派單 -> {reason}")
            return result

        if normalized_platform != ALLOWED_SINGLE_PLATFORM:
            reason = f"非單一核准平台（僅限 {ALLOWED_SINGLE_PLATFORM}，收到: {target_platform!r}）"
            self.record_blacklist(actor_tag=actor_tag, reason=reason)
            self.state.ad_dispatch_status = "BLOCKED_NON_SINGLE_PLATFORM"
            result = {
                "allowed": False,
                "platform": target_platform,
                "channel_tag": channel_tag,
                "status": self.state.ad_dispatch_status,
                "reason": reason,
            }
            print(f"[AD_DISPATCH] 阻擋派單 -> {reason}")
            return result

        self.state.ad_dispatch_status = "READY_SINGLE_PLATFORM_UBER_EATS_AD"
        self.state.notes.append(
            f"Uber Eats ad dispatch verified (single-platform={ALLOWED_SINGLE_PLATFORM}, channel={channel_tag})."
        )
        result = {
            "allowed": True,
            "platform": ALLOWED_SINGLE_PLATFORM,
            "channel_tag": channel_tag,
            "status": self.state.ad_dispatch_status,
        }
        print(
            f"[AD_DISPATCH] 單一平台檢核通過 -> 平台: {ALLOWED_SINGLE_PLATFORM} | 管道標記: {channel_tag}"
        )
        return result

    def load_and_verify_gemini_2_5_json(self) -> dict[str, Any]:
        """讀取 Gemini_2.5.json 設定欄位、檢核合規性並同步印出結果。"""
        config_path = self._find_repo_file("Gemini_2.5.json")
        if config_path is None:
            status = "CONFIG_FILE_MISSING"
            summary = {
                "found": False,
                "path": "Gemini_2.5.json",
                "status": status,
            }
            self.state.json_config_status = status
            self.state.json_config_summary = summary
            self.state.notes.append("Gemini_2.5.json not found during startup.")
            print(f"[JSON_CFG] 找不到 Gemini_2.5.json | 狀態: {status}")
            return summary

        data = json.loads(config_path.read_text(encoding="utf-8"))
        module_name = str(data.get("module_name", "")).strip()
        branch_name = str(data.get("active_branch", "")).strip()
        privacy = data.get("privacy_policy") or {}
        allowed_states = list(data.get("allowed_safety_states") or [])
        forbidden_keys = list(data.get("forbidden_payload_keys") or [])

        local_gps_only = bool(privacy.get("local_encrypted_gps_only", False))
        allow_external_export = bool(privacy.get("allow_external_gps_export", True))
        uber_eats_partner = bool(privacy.get("uber_eats_partner", True))

        is_valid = (
            module_name == STANDARD_MODEL_NAME
            and branch_name == EXPECTED_BRANCH
            and local_gps_only is True
            and allow_external_export is False
            and uber_eats_partner is False
        )
        status = "CONFIG_VERIFIED" if is_valid else "CONFIG_MISMATCH"

        summary = {
            "found": True,
            "path": str(config_path.relative_to(self.repo_root))
            if config_path.is_relative_to(self.repo_root)
            else config_path.name,
            "module_name": module_name,
            "active_branch": branch_name,
            "local_encrypted_gps_only": local_gps_only,
            "allow_external_gps_export": allow_external_export,
            "uber_eats_partner": uber_eats_partner,
            "allowed_safety_states_count": len(allowed_states),
            "forbidden_payload_keys_count": len(forbidden_keys),
            "valid": is_valid,
            "status": status,
        }

        self.state.json_config_status = status
        self.state.json_config_summary = summary
        self.state.driver_location_isolated = (
            local_gps_only and not allow_external_export
        )
        self.state.notes.append(
            f"Loaded Gemini_2.5.json -> {status} (module={module_name}, branch={branch_name}, states={len(allowed_states)}, forbidden_keys={len(forbidden_keys)})"
        )

        print(
            f"[JSON_CFG] 已讀取 Gemini_2.5.json | 狀態: {status} | 模型: {module_name} | 分支: {branch_name}"
        )
        print(
            f"[JSON_CFG] 隱私策略: 本機加密定位={local_gps_only}, 對外匯出={allow_external_export}, UberEats合作={uber_eats_partner} | 允許狀態數={len(allowed_states)} | 禁用欄位數={len(forbidden_keys)}"
        )

        if not is_valid:
            raise ValueError(
                f"Gemini_2.5.json 設定檢核未通過（status={status}），請確認 module_name、active_branch 與 privacy_policy。"
            )

        return summary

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
        """透過 AI-main.py 入口啟動檢核，並讀取 Gemini_2.5.json 設定。"""
        self.verify_guardrails()
        self.load_and_verify_gemini_2_5_json()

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
            "[OPEN] APL 權限鎖定已啟用；單一平台規則已載入；司機本機安全定位維持隔離。"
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

        # 1. 檢核 Uber Eats 廣告派單（單一平台規則）
        studio.evaluate_uber_eats_ad_dispatch(
            target_platform="UBER_EATS_AD_DISPATCH",
            channel_tag="FB_PUBLIC_CHANNEL",
            actor_tag="Wshao777_AD_DISPATCH",
        )

        # 2. 檢查 Gemini_2.5 安全路線圖狀態
        studio.check_gemini_2_5_route_map_status(
            candidate_payload={
                "safety_state": "SAFE_CLEAR",
                "grid_zone": "PUBLIC_GRID_ZONE_A",
            }
        )

        # 3. 檢查雷達派單 APL 權限
        studio.check_radar_dispatch_permission(
            requester="OPER_AI_GOVERNANCE",
            scope="grid_zone_summary_only",
            includes_raw_driver_gps=False,
        )

        studio.close_studio(reason="入口、廣告派單規則與模組檢核完成，執行關門工作室")
        return 0
    except Exception as exc:
        studio.close_studio(reason=f"例外觸發關門保護: {exc}")
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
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
    json_config_status: str = "UNCHECKED"
    json_config_summary: dict[str, Any] = field(default_factory=dict)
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
            "json_config_status": self.json_config_status,
            "json_config_summary": self.json_config_summary,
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
        script_path = Path(__file__).resolve()
        default_root = (
            script_path.parent.parent
            if script_path.parent.name == EXPECTED_BRANCH
            else script_path.parent
        )
        self.repo_root = repo_root or default_root
        self.state = StudioSessionState()
        self._is_closed = False

    def _find_repo_file(self, filename: str) -> Path | None:
        """優先在專案根目錄尋找設定／模組檔，其次查同層目錄。"""
        candidates = [
            self.repo_root / filename,
            Path(__file__).resolve().parent / filename,
        ]
        for path in candidates:
            if path.exists():
                return path
        return None

    def _load_gemini_2_5_module(self) -> Any | None:
        """動態載入 Gemini_2.5.py 模組。"""
        module_path = self._find_repo_file("Gemini_2.5.py")
        if module_path is None:
            return None

        spec = importlib.util.spec_from_file_location("gemini_2_5_mod", module_path)
        if spec is None or spec.loader is None:
            return None

        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def load_and_verify_gemini_2_5_json(self) -> dict[str, Any]:
        """讀取 Gemini_2.5.json 設定欄位、檢核合規性並同步印出結果。"""
        config_path = self._find_repo_file("Gemini_2.5.json")
        if config_path is None:
            status = "CONFIG_FILE_MISSING"
            summary = {
                "found": False,
                "path": "Gemini_2.5.json",
                "status": status,
            }
            self.state.json_config_status = status
            self.state.json_config_summary = summary
            self.state.notes.append("Gemini_2.5.json not found during startup.")
            print(f"[JSON_CFG] 找不到 Gemini_2.5.json | 狀態: {status}")
            return summary

        data = json.loads(config_path.read_text(encoding="utf-8"))
        module_name = str(data.get("module_name", "")).strip()
        branch_name = str(data.get("active_branch", "")).strip()
        privacy = data.get("privacy_policy") or {}
        allowed_states = list(data.get("allowed_safety_states") or [])
        forbidden_keys = list(data.get("forbidden_payload_keys") or [])

        local_gps_only = bool(privacy.get("local_encrypted_gps_only", False))
        allow_external_export = bool(privacy.get("allow_external_gps_export", True))
        uber_eats_partner = bool(privacy.get("uber_eats_partner", True))

        is_valid = (
            module_name == STANDARD_MODEL_NAME
            and branch_name == EXPECTED_BRANCH
            and local_gps_only is True
            and allow_external_export is False
            and uber_eats_partner is False
        )
        status = "CONFIG_VERIFIED" if is_valid else "CONFIG_MISMATCH"

        summary = {
            "found": True,
            "path": str(config_path.relative_to(self.repo_root))
            if config_path.is_relative_to(self.repo_root)
            else config_path.name,
            "module_name": module_name,
            "active_branch": branch_name,
            "local_encrypted_gps_only": local_gps_only,
            "allow_external_gps_export": allow_external_export,
            "uber_eats_partner": uber_eats_partner,
            "allowed_safety_states_count": len(allowed_states),
            "forbidden_payload_keys_count": len(forbidden_keys),
            "valid": is_valid,
            "status": status,
        }

        self.state.json_config_status = status
        self.state.json_config_summary = summary
        self.state.driver_location_isolated = (
            local_gps_only and not allow_external_export
        )
        self.state.notes.append(
            f"Loaded Gemini_2.5.json -> {status} (module={module_name}, branch={branch_name}, states={len(allowed_states)}, forbidden_keys={len(forbidden_keys)})"
        )

        print(
            f"[JSON_CFG] 已讀取 Gemini_2.5.json | 狀態: {status} | 模型: {module_name} | 分支: {branch_name}"
        )
        print(
            f"[JSON_CFG] 隱私策略: 本機加密定位={local_gps_only}, 對外匯出={allow_external_export}, UberEats合作={uber_eats_partner} | 允許狀態數={len(allowed_states)} | 禁用欄位數={len(forbidden_keys)}"
        )

        if not is_valid:
            raise ValueError(
                f"Gemini_2.5.json 設定檢核未通過（status={status}），請確認 module_name、active_branch 與 privacy_policy。"
            )

        return summary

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
        """透過 AI-main.py 入口啟動檢核，並讀取 Gemini_2.5.json 設定。"""
        self.verify_guardrails()
        self.load_and_verify_gemini_2_5_json()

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
[OPEN] Lightning Empire 入口已啟動 | 分支: Lightning-Empire | 模型: Gemini_2.5
[OPEN] APL 權限鎖定已啟用；司機本機安全定位維持隔離（不寫入雲端日誌或外部介面）。
[ROUTE_MAP] Gemini_2.5（Gemini_2.5.py）狀態: READY_LOCAL_ISOLATED | 安全狀態: CAUTION_TRAFFIC_OR_WEATHER | 網格: PUBLIC_GRID_ZONE_A
[RADAR_APL] 雷達派單權限檢查: ALLOW_GRID_ONLY（來源: OPER_AI_GOVERNANCE，範圍: grid_zone_summary_only）
[CLOSE] 工作室已關門（入口與模組檢核完成，執行關門工作室）。去識別化收尾紀錄已寫入: .studio_last_session.json
