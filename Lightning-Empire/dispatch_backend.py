"""Lightning Empire 單一平台廣告與派單後台模組（Lightning-Empire/dispatch_backend.py）

所屬倉庫：https://github.com/Wshao777/Lightning-Empire-Uber-Eats-AI
唯一運作分支：Lightning-Empire
標準 AI 角色命名：Gemini_2.5、OPER AI、APL（API Permission Lock）

原則：
1. 僅做單一平台（UBER_EATS_AD_DISPATCH）規則驗證、模擬派單紀錄與違規來源隔離。
2. 嚴禁 foodpanda（熊貓平台）接入；偵測到違規平台或未授權來源時記錄去識別化來源代號。
3. 零司機精確 GPS、電話或個人識別資訊外洩。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any


EXPECTED_BRANCH = "Lightning-Empire"
ALLOWED_SINGLE_PLATFORM = "UBER_EATS_AD_DISPATCH"
BLOCKED_PLATFORM_TOKENS = ("FOODPANDA", "PANDA", "FOOD_PANDA", "熊貓")


@dataclass
class DispatchBackendState:
    """去識別化模擬後台狀態。"""

    branch: str = EXPECTED_BRANCH
    single_platform_only: bool = True
    allowed_platform: str = ALLOWED_SINGLE_PLATFORM
    apl_default_deny: bool = True
    driver_gps_isolated: bool = True
    campaigns: list[dict[str, Any]] = field(default_factory=list)
    dispatch_logs: list[dict[str, Any]] = field(default_factory=list)
    violator_source_records: list[dict[str, str]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "branch": self.branch,
            "single_platform_only": self.single_platform_only,
            "allowed_platform": self.allowed_platform,
            "apl_default_deny": self.apl_default_deny,
            "driver_gps_isolated": self.driver_gps_isolated,
            "campaigns": self.campaigns,
            "dispatch_logs": self.dispatch_logs,
            "violator_source_records": self.violator_source_records,
        }


class SinglePlatformDispatchBackend:
    """Uber Eats 廣告派單模擬後台與單一平台隔離控制器。"""

    def __init__(self, repo_root: Path) -> None:
        self.repo_root = repo_root
        self.state = DispatchBackendState()

    def register_campaign(
        self,
        campaign_id: str,
        zone_grid: str = "PUBLIC_GRID_ZONE_A",
        mode: str = "SIMULATION_ONLY",
    ) -> dict[str, Any]:
        """建立模擬廣告活動紀錄（不涉及真實外部投放或司機精確座標）。"""
        record = {
            "campaign_id": campaign_id.strip(),
            "platform": ALLOWED_SINGLE_PLATFORM,
            "zone_grid": zone_grid.strip() or "PUBLIC_GRID_ZONE_A",
            "mode": mode,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        self.state.campaigns.append(record)
        return record

    def _record_violator_source(self, source_tag: str, reason: str) -> None:
        clean_tag = source_tag.strip() or "UNVERIFIED_SOURCE"
        for item in self.state.violator_source_records:
            if item["source_tag"] == clean_tag and item["reason"] == reason:
                return
        self.state.violator_source_records.append(
            {
                "source_tag": clean_tag,
                "reason": reason,
                "recorded_at": datetime.now(timezone.utc).isoformat(),
            }
        )

    def process_dispatch_proposal(
        self,
        target_platform: str,
        proposal_id: str,
        source_tag: str = "OPER_AI_QUEUE",
        apl_authorized: bool = True,
    ) -> dict[str, Any]:
        """檢核派單提案是否符合單一平台、APL 授權與禁熊貓規則。"""
        normalized = target_platform.strip().upper().replace(" ", "_")

        if any(tok in normalized for tok in BLOCKED_PLATFORM_TOKENS) or "熊貓" in target_platform:
            reason = f"BLOCKED_FOODPANDA_PLATFORM: {target_platform!r}"
            self._record_violator_source(source_tag=source_tag, reason=reason)
            log = {
                "proposal_id": proposal_id,
                "platform": target_platform,
                "accepted": False,
                "decision": "DENY_AND_RECORD_SOURCE",
                "reason": reason,
            }
            self.state.dispatch_logs.append(log)
            return log

        if normalized != ALLOWED_SINGLE_PLATFORM:
            reason = f"NON_SINGLE_PLATFORM: expected {ALLOWED_SINGLE_PLATFORM}, got {target_platform!r}"
            self._record_violator_source(source_tag=source_tag, reason=reason)
            log = {
                "proposal_id": proposal_id,
                "platform": target_platform,
                "accepted": False,
                "decision": "DENY_AND_RECORD_SOURCE",
                "reason": reason,
            }
            self.state.dispatch_logs.append(log)
            return log

        if not apl_authorized:
            reason = "APL_PERMISSION_LOCK_DENIED"
            log = {
                "proposal_id": proposal_id,
                "platform": ALLOWED_SINGLE_PLATFORM,
                "accepted": False,
                "decision": "DENY_BY_APL",
                "reason": reason,
            }
            self.state.dispatch_logs.append(log)
            return log

        log = {
            "proposal_id": proposal_id,
            "platform": ALLOWED_SINGLE_PLATFORM,
            "accepted": True,
            "decision": "ALLOW_SIMULATED_DISPATCH",
            "reason": "SINGLE_PLATFORM_AND_APL_VERIFIED",
        }
        self.state.dispatch_logs.append(log)
        return log

    def export_summary(self, output_name: str = ".dispatch_backend_state.json") -> Path:
        out_path = self.repo_root / output_name
        out_path.write_text(
            json.dumps(self.state.to_dict(), ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        return out_path
