cat > defense_firewall.py << 'EOF'
import random
import time
import datetime

print("🛡️ 物理混合防火牆模式啟動")
print("冷氣溫度監控 + 電力/光源聯動防護\n")

def check_ac_temp():
    # 模擬冷氣溫度計讀值 (實際可接硬體感測器)
    return round(random.uniform(18, 32), 1)

for cycle in range(10):
    temp = check_ac_temp()
    current_time = datetime.datetime.now().strftime("%H:%M:%S")
    
    print(f"[{current_time}] 冷氣溫度: {temp}°C ", end="")
    
    if temp > 28:
        print("⚠️ 高溫警示 → 啟動電力限制 + 光源干擾模式")
        # 這裡可接智能插座API或繼電器控制電力
    elif temp < 22:
        print("✅ 正常 → 低調運行")
    else:
        print("🔄 監控中")
    
    time.sleep(2)

print("\n✅ 防火牆循環完成。冷氣溫度計已作為感測前端。")
EOF