#!/usr/bin/env python3
"""
Lightning Empire — AI 風力發電模擬器（Termux 可執行）
Phase 1: 產生模擬風速、轉速、功率、溫度資料，並進行簡易異常偵測。
無需實體風機，適合本地開發與原型驗證。
"""

import random
import time
import json
from datetime import datetime

def generate_wind_data():
    """產生一筆模擬風機遙測資料"""
    wind_speed = round(random.uniform(3.0, 25.0), 2)          # m/s
    wind_direction = random.randint(0, 359)                    # degrees
    temperature = round(random.uniform(5.0, 40.0), 1)         # °C
    vibration = round(random.uniform(0.1, 2.5), 3)            # 相對值
    rpm = round(wind_speed * random.uniform(12, 18), 1)       # 簡易轉速估算
    power = round((wind_speed ** 3) * random.uniform(0.8, 1.2) * 5, 1)  # 簡易功率估算 (kW)

    # 簡易異常判斷
    anomaly = False
    reasons = []
    if wind_speed > 22:
        anomaly = True
        reasons.append("高風速")
    if vibration > 2.0:
        anomaly = True
        reasons.append("高振動")
    if temperature > 35:
        anomaly = True
        reasons.append("高溫")

    return {
        "timestamp": datetime.now().isoformat(),
        "wind_speed_mps": wind_speed,
        "wind_direction_deg": wind_direction,
        "temperature_c": temperature,
        "vibration": vibration,
        "rpm": rpm,
        "power_kw": power,
        "anomaly": anomaly,
        "anomaly_reasons": reasons
    }

def main():
    print("⚡ Lightning Empire — AI 風力發電模擬器")
    print("按 Ctrl+C 停止\n")
    
    try:
        while True:
            data = generate_wind_data()
            print(json.dumps(data, ensure_ascii=False, indent=2))
            
            if data["anomaly"]:
                print(f"⚠️  異常警示：{', '.join(data['anomaly_reasons'])}")
            
            print("-" * 50)
            time.sleep(3)  # 每 3 秒一筆
    except KeyboardInterrupt:
        print("\n模擬器已停止。")

if __name__ == "__main__":
    main()
