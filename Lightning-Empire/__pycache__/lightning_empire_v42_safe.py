#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Lightning Empire v4.2 Safe
12 Nodes / Non-Weapon Safety Simulation
Pydroid 3 / Python 3

安全邊界：
1. 本程式只做模擬、記錄、狀態查詢與通報模擬。
2. 不包含電擊、雷射、自動開火、/fire、/trigger 等傷害性控制。
3. 不連接門窗電擊器、雷射設備、陌生人偵測器或任何實體武器。
4. HTTP 服務預設只綁定 127.0.0.1，僅本機可存取。
"""

import json
import random
import threading
import time
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# ==================================================
# 基本設定
# ==================================================

VERSION = "4.2-safe"
HOST = "127.0.0.1"       # 預設只允許本機存取
PORT = 5100
INTERVAL = 5             # 每輪模擬間隔秒數
LOG_FILE = "lightning_empire_v42_safe.log"

HUMIDITY_FAN_ON = 70
NOISE_ALERT_DB = 78

# ==================================================
# 人道救援條款
# ==================================================

HUMANITARIAN_CLAUSE = [
    "高雄港區平民與傷患：無條件人道救援原則。",
    "伊朗衝突波及區（含代理戰）受影響人民：無條件人道救援、平民保護及傷患救助原則。",
    "不以國籍、政治立場或軍事身分歧視傷患救助。",
]

# ==================================================
# 12 節點配置：3 區 × 4 角色
# ==================================================

ROLE_MODULE = {
    "環境": "紫雷1号.py",
    "通訊": "紫雷2号.py",
    "備援": "紫雷3号.py",
    "通報": "紫雷4号.py",
}

REGIONS = {
    "台北市": [
        "台北節點01",
        "台北節點02",
        "台北節點03",
        "台北節點04",
    ],
    "台中逢甲至福科路": [
        "台中節點05",
        "台中節點06",
        "台中節點07",
        "台中節點08",
    ],
    "南投埔里": [
        "埔里節點09",
        "埔里節點10",
        "埔里節點11",
        "埔里節點12",
    ],
}

ROLES = ["環境", "通訊", "備援", "通報"]

# ==================================================
# 全域狀態
# ==================================================

NODES = []
NODES_LOCK = threading.Lock()
STOP_EVENT = threading.Event()

# ==================================================
# 日誌
# ==================================================

def log_event(message: str) -> None:
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] {message}"
    print(line)
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except OSError as exc:
        print(f"日誌寫入失敗：{exc}")

# ==================================================
# 節點初始化
# ==================================================

def initialize_nodes():
    nodes = []
    number = 1

    for region, names in REGIONS.items():
        for index, name in enumerate(names):
            role = ROLES[index]
            nodes.append({
                "id": number,
                "name": name,
                "region": region,
                "role": role,
                "module": ROLE_MODULE[role],
                "humidity": round(random.uniform(60, 85), 1),
                "noise": round(random.uniform(35, 70), 1),
                "vibration": 0,
                "motion": 0,
                "fan": False,
                "alert": False,
                "status": "ONLINE",
                "last_event": "初始化",
            })
            number += 1

    return nodes

# ==================================================
# 環境監測模擬
# ==================================================

def monitor_node(node: dict) -> dict:
    node["humidity"] = round(random.uniform(60, 90), 1)
    node["noise"] = round(random.uniform(35, 85), 1)
    node["vibration"] = random.choice([0, 0, 0, 1])
    node["motion"] = random.choice([0, 0, 0, 1])

    node["fan"] = node["humidity"] >= HUMIDITY_FAN_ON

    node["alert"] = (
        node["noise"] >= NOISE_ALERT_DB
        or node["vibration"] == 1
        or node["motion"] == 1
    )

    if node["alert"]:
        reasons = []
        if node["noise"] >= NOISE_ALERT_DB:
            reasons.append("噪音超標")
        if node["vibration"] == 1:
            reasons.append("振動事件")
        if node["motion"] == 1:
            reasons.append("移動事件")
        node["last_event"] = "、".join(reasons)
    else:
        node["last_event"] = "環境正常"

    return node

def safety_response(node: dict) -> None:
    if node["alert"]:
        log_event(
            f"安全警示：{node['name']}｜{node['role']}｜{node['module']}｜"
            f"噪音={node['noise']}dB｜振動={node['vibration']}｜移動={node['motion']}"
        )
        log_event(
            f"處理方式：{node['name']} 僅進行模擬警示、紀錄與人工確認；"
            "未啟動任何傷害性裝置。"
        )
    else:
        log_event(
            f"{node['name']}｜{node['role']}｜{node['module']}：環境正常。"
        )

# ==================================================
# HTTP 安全端點
# ==================================================

class SafeHandler(BaseHTTPRequestHandler):
    server_version = "LightningEmpireSafe/4.2"

    def _send_json(self, status_code: int, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/status":
            with NODES_LOCK:
                payload = {
                    "version": VERSION,
                    "mode": "SIMULATION_ONLY",
                    "weapon_control": "DISABLED",
                    "nodes": NODES,
                }
            self._send_json(200, payload)
        elif self.path == "/health":
            self._send_json(200, {"status": "ok", "mode": "SIMULATION_ONLY"})
        else:
            self._send_json(404, {"error": "not_found", "safe_endpoints": ["/status", "/health", "/relay", "/backup", "/notify"]})

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0") or 0)
        raw = self.rfile.read(length) if length else b"{}"
        try:
            data = json.loads(raw.decode("utf-8")) if raw else {}
        except (UnicodeDecodeError, json.JSONDecodeError):
            self._send_json(400, {"error": "invalid_json"})
            return

        if self.path == "/relay":
            log_event(f"通訊轉發模擬：{data}")
            self._send_json(200, {"status": "relayed_simulation", "weapon_control": "DISABLED"})
        elif self.path == "/backup":
            log_event(f"備援備份模擬：{data}")
            self._send_json(200, {"status": "backup_simulation", "weapon_control": "DISABLED"})
        elif self.path == "/notify":
            log_event(f"事件通報模擬：{data}")
            self._send_json(200, {"status": "notify_simulation", "weapon_control": "DISABLED"})
        else:
            self._send_json(404, {
                "error": "not_found",
                "note": "本系統不提供 /fire、/trigger 或任何傷害性控制端點。",
                "safe_endpoints": ["/relay", "/backup", "/notify"],
            })

    def log_message(self, fmt, *args):
        # 降低 HTTP 日誌噪音
        return

def run_server() -> None:
    server = ThreadingHTTPServer((HOST, PORT), SafeHandler)
    log_event(f"安全 HTTP 服務啟動：http://{HOST}:{PORT}（僅本機、模擬模式）")
    try:
        server.serve_forever()
    finally:
        server.server_close()

# ==================================================
# 主模擬迴圈
# ==================================================

def simulation_loop() -> None:
    while not STOP_EVENT.is_set():
        print("\n" + "=" * 60)
        print(f"Lightning Empire {VERSION}｜12 節點安全巡檢模擬")
        print("=" * 60)

        with NODES_LOCK:
            for region in REGIONS:
                print(f"\n【區域：{region}】")
                region_nodes = [n for n in NODES if n["region"] == region]
                for node in region_nodes:
                    monitor_node(node)
                    print(
                        f"Node {node['id']:02d}｜{node['role']}｜{node['module']}｜"
                        f"濕度={node['humidity']}%｜噪音={node['noise']}dB｜"
                        f"振動={node['vibration']}｜移動={node['motion']}｜"
                        f"排氣={'開' if node['fan'] else '待命'}｜"
                        f"警示={'是' if node['alert'] else '否'}"
                    )
                    safety_response(node)

        log_event("12 節點安全巡檢模擬完成")
        STOP_EVENT.wait(INTERVAL)

# ==================================================
# 入口
# ==================================================

def main() -> None:
    global NODES
    NODES = initialize_nodes()

    print("=" * 60)
    print(f"Lightning Empire {VERSION}")
    print("12 節點非武裝安全模擬系統")
    print("=" * 60)
    print("模式：SIMULATION_ONLY")
    print("實體電擊：未提供、未連接")
    print("實體雷射：未提供、未連接")
    print("自動開火：未提供、未連接")
    print(f"HTTP：http://{HOST}:{PORT}/status（僅本機）")
    print("=" * 60)

    print("\n===== 人道救援條款 =====")
    for item in HUMANITARIAN_CLAUSE:
        print(item)

    log_event("12 節點安全模擬初始化完成")

    server_thread = threading.Thread(target=run_server, daemon=True)
    server_thread.start()

    try:
        simulation_loop()
    except KeyboardInterrupt:
        print("\n收到停止指令。")
    finally:
        STOP_EVENT.set()
        log_event("安全模擬停止")
        print("系統已停止。")

if __name__ == "__main__":
    main()
