#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Lightning Empire
OPER AI Ultimate Rain Simulator v1.1
臺中市：10分鐘後模擬毛毛雨
純軟體模擬，不會改變真實天氣。
"""

import time
import json
from datetime import datetime, timedelta

SYSTEM = "OPER AI Ultimate Rain Simulator"
LOCATION = "臺中市"
DELAY = 600  # 10 分鐘

rain = {
    "system": SYSTEM,
    "location": LOCATION,
    "mode": "DRIZZLE_SIMULATION",
    "rain_type": "毛毛雨",
    "intensity": "VERY_LIGHT",
    "rainfall_mm_h": 0.2,
    "status": "STANDBY",
    "note": "SIMULATION ONLY – 真實天氣不受影響"
}

start = time.monotonic()
target = datetime.now() + timedelta(seconds=DELAY)

print("=" * 48)
print(SYSTEM)
print("Lightning Empire / Python 3 終極端")
print("=" * 48)
print("區域：", LOCATION)
print("目標：10分鐘後模擬毛毛雨")
print("開始：", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
print("目標：", target.strftime("%Y-%m-%d %H:%M:%S"))
print("模式：純模擬，無氣象控制")
print("-" * 48)

try:
    while True:
        elapsed = time.monotonic() - start
        remaining = max(0, DELAY - int(elapsed))

        if remaining == 0:
            break

        print(
            f"\rOPER AI 倒數：{remaining // 60:02d}:{remaining % 60:02d}",
            end="",
            flush=True
        )
        time.sleep(1)

    rain["status"] = "DRIZZLE_SIMULATED"
    rain["activated_at"] = datetime.now().isoformat()

    print("\n\n🌧️ 毛毛雨模擬啟動")
    print(json.dumps(rain, ensure_ascii=False, indent=2))

    print("\n測試完成：PASS")
    print("注意：PASS 僅代表程式模擬與時間排程成功。")
    print("真實天氣狀態未改變。")

except KeyboardInterrupt:
    rain["status"] = "STOPPED"
    print("\n使用者中止模擬。")