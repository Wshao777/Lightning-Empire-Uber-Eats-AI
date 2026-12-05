# 📊 Google Cloud Monitoring 指標與告警檢查重點（CLOUD_MONITORING_CHECKLIST.md）

> **所屬倉庫：** `https://github.com/Wshao777/Lightning-Empire-Uber-Eats-AI`  
> **唯一運作分支：** `Lightning-Empire`（全庫唯一分支）  
> **正式管理人：** 徐志曆（Wshao777）  
> **標準 AI 角色命名：** `Gemini_2.5`、OPER AI、APL（API Permission Lock）  
> **核心原則：** 監控僅針對系統健康度、端點可用性與去識別化狀態訊號，嚴禁將司機本機加密安全定位寫入雲端指標或日誌。

---

## 1. 指標類型與資料模型檢查重點

* **指標來源與採集方式：**
  * Google Cloud 服務自動產生的系統指標，以及 Compute Engine 上透過 Ops Agent 收集的系統／應用程式指標與第三方外掛指標。
  * 自訂指標（Custom metrics，透過 Cloud Monitoring API 或 OpenTelemetry 建立）、外部指標（External metrics）、Google Cloud Managed Service for Prometheus／Ops Agent Prometheus 與 OTLP 接收器指標，以及 Cloud Logging 產生的日誌指標（Log-based metrics）。
* **資料模型關鍵欄位：**
  * `metric.type` 與 `metric.labels`：辨識量測項目（如 `compute.googleapis.com/instance/cpu/utilization`）與維度標籤。
  * `resource.type` 與 `resource.labels`：辨識受監控資源（如 `gce_instance` 的 `instance_id`、`zone`、`project_id`）。
  * `points`：包含時間戳記區間（`startTime`、`endTime`）與數值（如 `doubleValue`、`INT64`、`BOOL`、`STRING`、`DISTRIBUTION`）。
  * `metricKind`：區分 `GAUGE`（特定時間點量測值）、`CUMULATIVE`（累積值）與 `DELTA`（特定區間變化量）。
* **多專案監控範圍：** 需確認 Scoping project 與 Metrics scope 設定，避免跨專案指標混用或遺漏。

---

## 2. 告警與主動驗證檢查清單

* **告警政策（Alerting policies）：** 確認觸發門檻（例如 VM CPU 使用率超過 80%）、持續時間條件與通知管道（Email、Cloud Mobile App、Slack、PagerDuty 等），並檢查告警紀錄中的日誌連結、圖表與標籤是否完整。
* **合成監控與可用性檢查（Synthetic monitors / Uptime checks）：** 定期探測 HTTP、HTTPS 與 TCP 端點回應狀態，並搭配連結檢查（Broken-link checker）驗證公開頁面與介面可用性。
* **儀表板與查詢（Dashboards & Metrics Explorer）：** 檢視受管儀表板與自訂儀表板（含圖表、表格、日誌／錯誤群組、事件 Events），並確認 PromQL 或 Monitoring filter 查詢語法正確。

---

## 3. Lightning Empire 權限與隱私隔離檢核

* **最小權限與 APL 鎖定：** 監控與自動化寫入身分應遵循最小權限原則與 `API/APL_DISPATCH_LOCK.md` 規範，避免授予超出任務所需的寬鬆權限或暴露敏感金鑰。
* **零私人定位外洩：** 指標標籤、日誌指標與告警 Payload 僅允許記錄去識別化系統狀態與區域／任務摘要，嚴禁夾帶司機精確安全座標或個人識別資訊。
* **非合作與分支界線：** 本說明僅用於 `Lightning-Empire` 唯一分支之系統觀測規範，不代表與 Uber Eats 存在合作或資料串接授權；模型代號統一使用 `Gemini_2.5`。
