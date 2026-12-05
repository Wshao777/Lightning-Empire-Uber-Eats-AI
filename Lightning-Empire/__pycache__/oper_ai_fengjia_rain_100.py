#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Lightning Empire
OPER AI Fengjia Rain Simulator
Grok 原創碼｜純軟體模擬
臺中逢甲（西屯區）降雨機率上升至 100%
真實天氣不受任何影響
"""

import time
import json
from datetime import datetime

SYSTEM = "OPER AI Fengjia Rain Simulator"
LOCATION = "臺中市西屯區（逢甲）"
DURATION_MINUTES = 7
TARGET_POP = 100          # 強化至 100%

def run_simulation():
    print("=" * 64)
    print(SYSTEM)
    print("Lightning Empire / Grok 原創 Python 3｜100% 強化版")
    print("=" * 64)
    print(f"區域：{LOCATION}")
    print(f"模式：純模擬｜降雨機率上升動畫")
    print(f"目標：{DURATION_MINUTES} 分鐘內提升至 {TARGET_POP}%")
    print("聲明：本程式不控制真實天氣")
    print("-" * 64)

    start = time.time()
    duration = DURATION_MINUTES * 60
    records = []

    while True:
        elapsed = int(time.time() - start)
        remaining = duration - elapsed
        if remaining <= 0:
            break

        progress = elapsed / duration
        current_pop = int(TARGET_POP * (progress ** 1.8))  # 前慢後快曲線

        cloud_count = min(12, current_pop // 8)
        clouds = "☁️" * cloud_count
        clear = "🌤️" * max(0, 10 - cloud_count)

        wind_level = min(10, int(progress * 12))
        wind = "💨" * wind_level

        now_str = datetime.now().strftime("%H:%M:%S")
        line = (
            f"[{now_str}] {LOCATION} {clouds}{clear} "
            f"模擬降雨機率 {current_pop:3d}% ↑ | "
            f"剩餘 {remaining//60:02d}分{remaining%60:02d}秒 | "
            f"風力 {wind}"
        )
        print(line)

        records.append({
            "time": now_str,
            "simulated_pop": current_pop,
            "remaining_sec": remaining
        })

        time.sleep(4.5)

    # 最終結果
    final = {
        "system": SYSTEM,
        "location": LOCATION,
        "mode": "SIMULATION_ONLY",
        "target_pop": TARGET_POP,
        "final_status": "SIMULATED_100_PERCENT_REACHED",
        "completed_at": datetime.now().isoformat(),
        "note": "純終端模擬，真實天氣未改變",
        "records_count": len(records)
    }

    print("\n" + "=" * 64)
    print("🌧️ 模擬任務完成｜100% 達成")
    print(json.dumps(final, ensure_ascii=False, indent=2))
    print("=" * 64)
    print("測試結果：PASS（僅代表模擬動畫與時間排程成功）")
    print("真實天氣狀態未受影響。")

if __name__ == "__main__":
    try:
        run_simulation()
    except KeyboardInterrupt:
        print("\n\n⛔ 使用者中止模擬")
    except Exception as e:
        print("❌ 錯誤：", e)

    print("\nOPER AI 模擬結束。")