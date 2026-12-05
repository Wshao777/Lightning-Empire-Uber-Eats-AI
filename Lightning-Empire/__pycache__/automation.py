#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Lightning Empire | OPER AI Automation Hub
File: automation.py
Version: 1.0.0

本程式是可在 Pydroid 3 / Termux 執行的本地整合骨架。
- 使用標準函式庫，不需要先安裝第三方套件。
- 將 Smart Drive、車牌辨識介面、視覺、環境監測、安全警報及眼鏡橋接
  統一交由 OPER AI Core 調度。
- 車牌 OCR 採 Adapter 介面；未接入真正 OCR 引擎時，不會假裝辨識成功。
- 不包含電擊、雷射、傷害性陷阱、監控關閉或隱蔽攻擊功能。
- 不會控制車輛行駛、引擎、方向盤、煞車或車鎖。
"""

from __future__ import annotations

import json
import logging
import re
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Protocol


APP_NAME = "Lightning Empire / OPER AI"
VERSION = "1.0.0"
BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "oper_ai_output"
EVENT_LOG = OUTPUT_DIR / "events.jsonl"
LATEST_REPORT = OUTPUT_DIR / "latest_report.json"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def ensure_output_dir() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def write_json(path: Path, data: Dict[str, Any]) -> None:
    ensure_output_dir()
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def append_event(event: Dict[str, Any]) -> None:
    ensure_output_dir()
    with EVENT_LOG.open("a", encoding="utf-8") as file:
        file.write(json.dumps(event, ensure_ascii=False) + "\n")


@dataclass
class AIResult:
    module: str
    status: str
    risk_level: str
    summary: str
    alerts: List[str] = field(default_factory=list)
    data: Dict[str, Any] = field(default_factory=dict)
    timestamp: str = field(default_factory=utc_now)


class Module(Protocol):
    name: str

    def run(self, payload: Dict[str, Any]) -> AIResult:
        ...


class OperAICore:
    """中央分析層：統一接收模組結果，不直接控制實體設備。"""

    RISK_ORDER = {"LOW": 0, "MEDIUM": 1, "HIGH": 2, "UNKNOWN": -1}

    def analyze(self, result: AIResult) -> Dict[str, Any]:
        normalized = asdict(result)
        normalized["core"] = APP_NAME
        normalized["core_version"] = VERSION
        normalized["analysis_time"] = utc_now()
        normalized["safety_scope"] = "ADVISORY_AND_SIMULATION_ONLY"
        return normalized

    def combine(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        levels = [r.get("risk_level", "UNKNOWN") for r in results]
        highest = max(
            levels,
            key=lambda level: self.RISK_ORDER.get(level, -1),
            default="UNKNOWN",
        )
        return {
            "system": APP_NAME,
            "version": VERSION,
            "timestamp": utc_now(),
            "overall_risk": highest,
            "module_count": len(results),
            "results": results,
            "vehicle_actuation_enabled": False,
        }


class SmartDriveModule:
    name = "smart_drive"

    def run(self, payload: Dict[str, Any]) -> AIResult:
        speed = payload.get("speed_kmh")
        gps = payload.get("gps", {})
        alerts: List[str] = []
        risk = "LOW"

        if speed is not None:
            try:
                speed = float(speed)
                if speed < 0:
                    raise ValueError
            except (TypeError, ValueError):
                return AIResult(
                    self.name, "invalid_input", "UNKNOWN",
                    "車速資料格式錯誤", ["請提供非負數值車速"]
                )

        if gps:
            lat, lon = gps.get("latitude"), gps.get("longitude")
            try:
                lat, lon = float(lat), float(lon)
                if not (-90 <= lat <= 90 and -180 <= lon <= 180):
                    raise ValueError
                gps = {"latitude": lat, "longitude": lon}
            except (TypeError, ValueError):
                alerts.append("GPS 座標無效或超出範圍")
                risk = "MEDIUM"
                gps = {"valid": False}

        scene = str(payload.get("scene_text", "")).lower()
        if any(word in scene for word in ("行人", "pedestrian", "碰撞", "collision")):
            alerts.append("偵測到高優先級道路情境文字提示")
            risk = "HIGH"
        elif any(word in scene for word in ("障礙物", "obstacle", "雨天", "rain")):
            alerts.append("偵測到道路注意事項")
            risk = "MEDIUM" if risk != "HIGH" else risk

        return AIResult(
            self.name,
            "processed",
            risk,
            "Smart Drive 資料已完成規則檢查；不是自動駕駛控制。",
            alerts or ["沒有觸發文字規則；不代表道路安全"],
            {"speed_kmh": speed, "gps": gps, "scene_text": scene},
        )


class PlateRecognitionAdapter:
    """
    OCR 介面。
    將來可在此接入經授權的本機 OCR 引擎。
    未設定 OCR 引擎時，回報 not_configured，不會虛構車牌結果。
    """

    name = "plate_recognition"

    def __init__(self, ocr_engine: Optional[Any] = None):
        self.ocr_engine = ocr_engine

    @staticmethod
    def normalize_plate(text: str) -> str:
        return re.sub(r"[^A-Z0-9-]", "", text.upper())

    def run(self, payload: Dict[str, Any]) -> AIResult:
        image_path = payload.get("image_path")
        authorized = bool(payload.get("authorized_test_image", False))

        if not authorized:
            return AIResult(
                self.name, "blocked", "UNKNOWN",
                "未確認影像使用授權，車牌辨識未執行。",
                ["僅接受自有、授權或合法測試影像"],
            )

        if not image_path:
            return AIResult(
                self.name, "missing_input", "UNKNOWN",
                "尚未提供測試圖片路徑。",
                ["請提供 image_path"],
            )

        path = Path(str(image_path)).expanduser()
        if not path.is_file():
            return AIResult(
                self.name, "file_not_found", "UNKNOWN",
                "找不到指定圖片。",
                [str(path)],
            )

        if self.ocr_engine is None:
            return AIResult(
                self.name, "not_configured", "UNKNOWN",
                "圖片已通過檔案檢查，但尚未接入 OCR 引擎。",
                ["目前沒有產生車牌辨識結果"],
                {"image_name": path.name},
            )

        # OCR 引擎必須提供 recognize(image_path) -> dict
        raw = self.ocr_engine.recognize(str(path))
        plate = self.normalize_plate(str(raw.get("plate", "")))
        confidence = float(raw.get("confidence", 0.0))

        if not plate or not 0.0 <= confidence <= 1.0:
            return AIResult(
                self.name, "invalid_ocr_result", "UNKNOWN",
                "OCR 回傳資料無效。",
            )

        return AIResult(
            self.name, "recognized", "LOW",
            "已取得 OCR 候選結果，仍需人工核對。",
            ["辨識結果不得單獨作為執法或車輛控制依據"],
            {
                "plate_candidate": plate,
                "confidence": confidence,
                "image_name": path.name,
                "raw_image_stored": False,
            },
        )


class EnvironmentModule:
    name = "environment"

    def run(self, payload: Dict[str, Any]) -> AIResult:
        alerts: List[str] = []
        risk = "LOW"
        humidity = payload.get("humidity_percent")
        noise = payload.get("noise_db")

        try:
            if humidity is not None:
                humidity = float(humidity)
                if not 0 <= humidity <= 100:
                    raise ValueError
                if humidity >= 70:
                    alerts.append("濕度偏高：建議檢查通風與除濕")
                    risk = "MEDIUM"
            if noise is not None:
                noise = float(noise)
                if not 0 <= noise <= 200:
                    raise ValueError
                if noise >= 70:
                    alerts.append("噪音偏高：建議檢查隔音狀態")
                    risk = "MEDIUM" if risk != "HIGH" else risk
        except (TypeError, ValueError):
            return AIResult(
                self.name, "invalid_input", "UNKNOWN",
                "環境感測資料格式或範圍錯誤。",
            )

        fan_states = {
            "fan_1": bool(humidity is not None and humidity >= 70),
            "fan_2": bool(humidity is not None and humidity >= 70),
            "fan_3": bool(humidity is not None and humidity >= 70),
        }

        return AIResult(
            self.name,
            "processed",
            risk,
            "環境資料分析完成；排氣扇與窗戶僅輸出建議狀態。",
            alerts or ["環境數值未觸發提醒"],
            {
                "humidity_percent": humidity,
                "noise_db": noise,
                "suggested_fans": fan_states,
                "soundproof_window_status": "recommend_check" if noise and noise >= 70 else "normal",
                "physical_actuator_connected": False,
            },
        )


class SecurityModule:
    name = "security"

    def run(self, payload: Dict[str, Any]) -> AIResult:
        contact = bool(payload.get("contact_detected", False))
        camera_online = bool(payload.get("camera_online", True))
        alerts = []

        if contact:
            alerts.append("門窗或鐵窗感測器觸發：發出警報並通知管理者")
        if not camera_online:
            alerts.append("監視器離線：通知管理者檢查，不會自動關閉監視器")

        return AIResult(
            self.name,
            "alert" if alerts else "normal",
            "HIGH" if contact else ("MEDIUM" if not camera_online else "LOW"),
            "安全事件監測完成；僅提供警報與通知。",
            alerts or ["未觸發安全事件"],
            {
                "alarm_recommended": contact,
                "lighting_recommended": contact,
                "camera_online": camera_online,
                "harmful_defense_devices_enabled": False,
            },
        )


class OpticalBridgeModule:
    name = "optical_bridge"

    def run(self, payload: Dict[str, Any]) -> AIResult:
        display_items = payload.get("display_items", [])
        if not isinstance(display_items, list):
            display_items = []
        return AIResult(
            self.name,
            "queued",
            "LOW",
            "眼鏡顯示資料已整理；尚未連接實體眼鏡。",
            [],
            {
                "display_items": display_items,
                "hardware_connected": False,
            },
        )


class AutomationHub:
    def __init__(self):
        self.core = OperAICore()
        self.modules: Dict[str, Module] = {
            "smart_drive": SmartDriveModule(),
            "plate_recognition": PlateRecognitionAdapter(),
            "environment": EnvironmentModule(),
            "security": SecurityModule(),
            "optical_bridge": OpticalBridgeModule(),
        }

    def run(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        results: List[Dict[str, Any]] = []

        for name, module in self.modules.items():
            module_payload = payload.get(name, {})
            if not isinstance(module_payload, dict):
                module_payload = {}
            result = module.run(module_payload)
            analyzed = self.core.analyze(result)
            results.append(analyzed)
            append_event(analyzed)

        report = self.core.combine(results)
        write_json(LATEST_REPORT, report)
        return report


def demo_payload() -> Dict[str, Any]:
    """安全演練資料；不連接實體車輛或感測器。"""
    return {
        "smart_drive": {
            "speed_kmh": 0,
            "gps": {"latitude": 24.1477, "longitude": 120.6736},
            "scene_text": "測試場景：前方有障礙物，請注意",
        },
        "plate_recognition": {
            # 預設不執行 OCR；使用者需自行提供合法測試圖片並明確授權。
            "authorized_test_image": False,
        },
        "environment": {
            "humidity_percent": 74.1,
            "noise_db": 52,
        },
        "security": {
            "contact_detected": False,
            "camera_online": True,
        },
        "optical_bridge": {
            "display_items": [
                "OPER AI Smart Drive：模擬模式",
                "GPS：測試座標",
                "車輛控制：停用",
            ],
        },
    }


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    print("=" * 68)
    print(f"{APP_NAME} | Automation Hub v{VERSION}")
    print("本地整合測試模式：不控制實車、不啟動傷害性裝置")
    print("=" * 68)

    hub = AutomationHub()
    report = hub.run(demo_payload())

    print(f"整體風險：{report['overall_risk']}")
    print(f"完成模組：{report['module_count']}")
    for item in report["results"]:
        print(f"- {item['module']}: {item['status']} / {item['risk_level']}")
        for alert in item["alerts"]:
            print(f"    • {alert}")

    print("\n輸出檔案：")
    print(f"- {LATEST_REPORT}")
    print(f"- {EVENT_LOG}")
    print("\n注意：本次是本機模擬資料測試，不代表已連接攝影機、GPS、眼鏡或實車。")


if __name__ == "__main__":
    main()
