"""Gemini_2.5 衛星安全路線圖狀態與 Payload 淨化模組（Gemini_2.5.py）

所屬倉庫：https://github.com/Wshao777/Lightning-Empire-Uber-Eats-AI
唯一運作分支：Lightning-Empire
正式管理人：徐志曆（Wshao777）
核心原則：僅處理去識別化安全狀態與網格摘要，嚴禁保留或外傳司機原始座標與個資。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


MODEL_NAME = "Gemini_2.5"
EXPECTED_BRANCH = "Lightning-Empire"
ALLOWED_STATES = (
    "SAFE_CLEAR",
    "CAUTION_TRAFFIC_OR_WEATHER",
    "AVOID_HIGH_RISK_ROUTE",
)
FORBIDDEN_KEYS = frozenset(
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


@dataclass(frozen=True)
class RouteSafetySnapshot:
    model_name: str
    branch: str
    safety_state: str
    grid_zone: str
    local_gps_isolated: bool = True

    def to_dict(self) -> dict[str, Any]:
        return {
            "model_name": self.model_name,
            "branch": self.branch,
            "safety_state": self.safety_state,
            "grid_zone": self.grid_zone,
            "local_gps_isolated": self.local_gps_isolated,
        }


def sanitize_telemetry_payload(payload: dict[str, Any]) -> dict[str, Any]:
    """移除任何可能外洩原始定位或個人識別資訊的欄位。"""
    return {
        key: value
        for key, value in payload.items()
        if key.lower() not in FORBIDDEN_KEYS
    }


def evaluate_route_safety(
    safety_state: str = "SAFE_CLEAR",
    grid_zone: str = "PUBLIC_GRID_DEFAULT",
    branch: str = EXPECTED_BRANCH,
) -> RouteSafetySnapshot:
    """產生去識別化的 Gemini_2.5 路線安全狀態快照。"""
    if branch != EXPECTED_BRANCH:
        raise ValueError(f"僅允許 {EXPECTED_BRANCH} 分支，收到: {branch!r}")

    normalized_state = (
        safety_state if safety_state in ALLOWED_STATES else "AVOID_HIGH_RISK_ROUTE"
    )
    return RouteSafetySnapshot(
        model_name=MODEL_NAME,
        branch=branch,
        safety_state=normalized_state,
        grid_zone=grid_zone or "PUBLIC_GRID_DEFAULT",
        local_gps_isolated=True,
    )


if __name__ == "__main__":
    clean_sample = sanitize_telemetry_payload(
        {
            "safety_state": "CAUTION_TRAFFIC_OR_WEATHER",
            "grid_zone": "TAICHUNG_XITUN_GRID_01",
            "latitude": 24.16,  # 會被自動過濾掉，不進入輸出
            "longitude": 120.64,  # 會被自動過濾掉，不進入輸出
        }
    )
    snapshot = evaluate_route_safety(
        safety_state=clean_sample["safety_state"],
        grid_zone=clean_sample["grid_zone"],
    )
    print(snapshot.to_dict())
