#!/usr/bin/env python3
"""
Lightning Empire — AI Wind Energy Simulator
Phase 1: Wind Energy Simulation + AI Analysis + Dashboard + Optional Telegram Alert

Usage on Termux:
  pkg install python
  python lightning_empire_wind_simulator.py

Access Dashboard: http://localhost:8080
"""

import random
import time
import math
import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from datetime import datetime
import threading
import urllib.request
import urllib.parse

# ==================== Configuration ====================
PORT = 8080
TELEGRAM_BOT_TOKEN = ""  # Set your bot token here if available
TELEGRAM_CHAT_ID = ""    # Set your chat ID here if available

# Simulation parameters
BASE_WIND_SPEED = 8.0  # m/s
TURBINE_RATED_POWER = 2000  # kW
CUT_IN_SPEED = 3.0
RATED_SPEED = 12.0
CUT_OUT_SPEED = 25.0

# ==================== Data Generation ====================
class WindTurbineSimulator:
    def __init__(self):
        self.history = []
        self.anomalies = []

    def generate_data(self):
        # Simulate realistic wind with some variation and occasional anomaly
        wind_speed = max(0, random.gauss(BASE_WIND_SPEED, 2.5))
        wind_direction = random.uniform(0, 360)
        temperature = random.uniform(15, 35)
        vibration = random.gauss(0.5, 0.2)
        rpm = self._calculate_rpm(wind_speed)
        power = self._calculate_power(wind_speed)

        # Introduce occasional anomaly
        is_anomaly = random.random() < 0.05
        if is_anomaly:
            vibration *= random.uniform(3, 6)
            power *= random.uniform(0.4, 0.7)

        data = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "wind_speed_ms": round(wind_speed, 2),
            "wind_direction_deg": round(wind_direction, 1),
            "temperature_c": round(temperature, 1),
            "vibration_mm_s": round(vibration, 3),
            "rpm": round(rpm, 1),
            "power_kw": round(power, 1),
            "anomaly": is_anomaly,
            "status": "ANOMALY DETECTED" if is_anomaly else "NORMAL"
        }

        self.history.append(data)
        if len(self.history) > 100:
            self.history.pop(0)

        if is_anomaly:
            self.anomalies.append(data)
            self._send_telegram_alert(data)

        return data

    def _calculate_rpm(self, wind_speed):
        if wind_speed < CUT_IN_SPEED:
            return 0
        return min(18, 5 + (wind_speed - CUT_IN_SPEED) * 1.2)

    def _calculate_power(self, wind_speed):
        if wind_speed < CUT_IN_SPEED or wind_speed > CUT_OUT_SPEED:
            return 0
        if wind_speed >= RATED_SPEED:
            return TURBINE_RATED_POWER
        # Simple cubic approximation for partial load
        fraction = ((wind_speed - CUT_IN_SPEED) / (RATED_SPEED - CUT_IN_SPEED)) ** 3
        return TURBINE_RATED_POWER * fraction

    def _send_telegram_alert(self, data):
        if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
            return
        message = (
            f"⚡ Lightning Empire Wind Alert\n"
            f"Status: {data['status']}\n"
            f"Power: {data['power_kw']} kW\n"
            f"Wind Speed: {data['wind_speed_ms']} m/s\n"
            f"Vibration: {data['vibration_mm_s']} mm/s\n"
            f"Time: {data['timestamp']}"
        )
        try:
            url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
            data_payload = urllib.parse.urlencode({
                "chat_id": TELEGRAM_CHAT_ID,
                "text": message
            }).encode()
            req = urllib.request.Request(url, data=data_payload)
            urllib.request.urlopen(req, timeout=5)
        except Exception:
            pass  # Silent fail if no network or invalid token

# ==================== Web Dashboard ====================
simulator = WindTurbineSimulator()

HTML_DASHBOARD = """
<!DOCTYPE html>
<html lang="zh-TW">
<head>
    <meta charset="UTF-8">
    <title>Lightning Empire — AI Wind Energy Dashboard</title>
    <style>
        body { font-family: Arial, sans-serif; background: #0a0e27; color: #e0e0e0; margin: 0; padding: 20px; }
        h1 { color: #00d4ff; text-align: center; }
        .container { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 20px; max-width: 1200px; margin: auto; }
        .card { background: #1a1f3a; padding: 20px; border-radius: 12px; box-shadow: 0 4px 15px rgba(0,212,255,0.2); }
        .value { font-size: 2em; color: #00ff9d; font-weight: bold; }
        .anomaly { color: #ff4d4d; }
        table { width: 100%; border-collapse: collapse; margin-top: 20px; }
        th, td { padding: 8px; text-align: left; border-bottom: 1px solid #333; }
        th { background: #00d4ff22; }
    </style>
</head>
<body>
    <h1>⚡ LIGHTNING EMPIRE — AI Wind Energy Monitor</h1>
    <div class="container">
        <div class="card">
            <h3>Wind Speed</h3>
            <div class="value" id="wind_speed">--</div>
            <div>m/s</div>
        </div>
        <div class="card">
            <h3>Power Output</h3>
            <div class="value" id="power">--</div>
            <div>kW</div>
        </div>
        <div class="card">
            <h3>RPM</h3>
            <div class="value" id="rpm">--</div>
        </div>
        <div class="card">
            <h3>Vibration</h3>
            <div class="value" id="vibration">--</div>
            <div>mm/s</div>
        </div>
        <div class="card">
            <h3>Status</h3>
            <div class="value" id="status">--</div>
        </div>
        <div class="card">
            <h3>Temperature</h3>
            <div class="value" id="temp">--</div>
            <div>°C</div>
        </div>
    </div>
    <h2 style="text-align:center; margin-top:40px;">Recent Data Log</h2>
    <table id="log_table">
        <thead><tr><th>Time</th><th>Wind (m/s)</th><th>Power (kW)</th><th>Vibration</th><th>Status</th></tr></thead>
        <tbody></tbody>
    </table>
    <script>
        function updateDashboard() {
            fetch('/data')
                .then(r => r.json())
                .then(data => {
                    document.getElementById('wind_speed').textContent = data.wind_speed_ms;
                    document.getElementById('power').textContent = data.power_kw;
                    document.getElementById('rpm').textContent = data.rpm;
                    document.getElementById('vibration').textContent = data.vibration_mm_s;
                    document.getElementById('temp').textContent = data.temperature_c;
                    const statusEl = document.getElementById('status');
                    statusEl.textContent = data.status;
                    statusEl.className = data.anomaly ? 'value anomaly' : 'value';

                    const tbody = document.querySelector('#log_table tbody');
                    tbody.innerHTML = '';
                    data.history.slice(-15).reverse().forEach(row => {
                        const tr = document.createElement('tr');
                        tr.innerHTML = `<td>${row.timestamp}</td><td>${row.wind_speed_ms}</td><td>${row.power_kw}</td><td>${row.vibration_mm_s}</td><td>${row.status}</td>`;
                        if (row.anomaly) tr.style.color = '#ff4d4d';
                        tbody.appendChild(tr);
                    });
                });
        }
        setInterval(updateDashboard, 2000);
        updateDashboard();
    </script>
</body>
</html>
"""

class DashboardHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(HTML_DASHBOARD.encode('utf-8'))
        elif self.path == '/data':
            data = simulator.generate_data()
            response = {
                **data,
                "history": simulator.history[-20:]
            }
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(response).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        return  # Suppress default logging

def run_server():
    server = HTTPServer(('0.0.0.0', PORT), DashboardHandler)
    print(f"⚡ Lightning Empire Wind Simulator running on http://localhost:{PORT}")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nSimulator stopped.")
        server.server_close()

if __name__ == "__main__":
    run_server()
