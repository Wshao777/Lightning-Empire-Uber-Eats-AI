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

---https://status.cloud.google.com/

https://support.google.com/analytics/answer/9304153



## 2. 告警與主動驗證檢查清單

* **告警政策（Alerting policies）：** 確認觸發門檻（例如 VM CPU 使用率超過 80%）、持續時間條件與通知管道（Email、Cloud Mobile App、Slack、PagerDuty 等），並檢查告警紀錄中的日誌連結、圖表與標籤是否完整。
* **合成監控與可用性檢查（Synthetic monitors / Uptime checks）：** 定期探測 HTTP、HTTPS 與 TCP 端點回應狀態，並搭配連結檢查（Broken-link checker）驗證公開頁面與介面可用性。
* **儀表板與查詢（Dashboards & Metrics Explorer）：** 檢視受管儀表板與自訂儀表板（含圖表、表格、日誌／錯誤群組、事件 Events），並確認 PromQL 或 Monitoring filter 查詢語法正確。

---

## 3. Lightning Empire 權限與隱私隔離檢核

* **最小權限與 APL 鎖定：** 監控與自動化寫入身分應遵循最小權限原則與 `API/APL_DISPATCH_LOCK.md` 規範，避免授予超出任務所需的寬鬆權限或暴露敏感金鑰。
* **零私人定位外洩：** 指標標籤、日誌指標與告警 Payload 僅允許記錄去識別化系統狀態與區域／任務摘要，嚴禁夾帶司機精確安全座標或個人識別資訊。
* **非合作與分支界線：** 本說明僅用於 `Lightning-Empire` 唯一分支之系統觀測規範，不代表與 Uber Eats 存在合作或資料串接授權；模型代號統一使用 `Gemini_2.5`。

 DOCS_MD/CLOUD_MONITORING_CHECKLIST.md 的 VM CPU 使用率 與 端點可用性（Uptime Check） 查詢範例（涵蓋 Monitoring filter 與 PromQL），以及建議放置的位置與整合區塊。
一、建議放在 DOCS_MD/CLOUD_MONITORING_CHECKLIST.md 的哪裡？
最合適的位置是放在原本的 「2. 告警與主動驗證檢查清單」 之後（可新增為 「2.1 常用查詢語法範例（Monitoring Filter 與 PromQL）」 或獨立成 「3. 查詢語法範例」，再將原本的「3. Lightning Empire 權限與隱私隔離檢核」順延為第 4 節），這樣在實際排查告警或設定圖表時，可以直接對照指標與查詢語法。
二、VM CPU 使用率與端點可用性查詢範例
1. Monitoring Filter（適合 REST API、告警條件篩選器）
 * VM CPU 使用率（依特定 VM 實例或區域篩選）：
   resource.type = "gce_instance"
AND metric.type = "compute.googleapis.com/instance/cpu/utilization"
AND resource.labels.zone = "asia-east1-b"

 * 端點可用性檢查失敗（Uptime Check check_passed 為 false）：
   metric.type = "monitoring.googleapis.com/uptime_check/check_passed"
AND metric.labels.check_id = "YOUR_UPTIME_CHECK_ID"
AND metric.labels.check_passed = false

 * 端點回應延遲（Uptime Check request_latency）：
   metric.type = "monitoring.googleapis.com/uptime_check/request_latency"
AND metric.labels.check_id = "YOUR_UPTIME_CHECK_ID"

2. PromQL（適合 Metrics Explorer Code 分頁、自訂儀表板圖表與 PromQL 告警政策）
在 Cloud Monitoring 的傳統 PromQL 對應規則中，指標名稱會將第一個 / 轉為 :，其餘 . 與 / 轉為 _（例如 [compute.googleapis.com/instance/cpu/utilization](https://compute.googleapis.com/instance/cpu/utilization) 對應 compute_googleapis_com:instance_cpu_utilization）。
 * VM CPU 使用率（保留各實例原始比例、不跨實例直接加總，並可搭配門檻判斷如 > 0.80）：
   compute_googleapis_com:instance_cpu_utilization{
  monitored_resource="gce_instance",
  zone=~"asia-east1-.*"
}

 * 端點可用性通過率（計算過去 5 分鐘各探測節點通過比例）：
   avg_over_time(
  monitoring_googleapis_com:uptime_check_check_passed{
    check_id="YOUR_UPTIME_CHECK_ID"
  }[5m]
)

 * 端點回應延遲（觀察各檢查位置平均延遲，毫秒級視指標單位而定）：
   avg by (checker_location) (
  monitoring_googleapis_com:uptime_check_request_latency{
    check_id="YOUR_UPTIME_CHECK_ID"
  }
)

三、可直接貼入 DOCS_MD/CLOUD_MONITORING_CHECKLIST.md 的新增段落
你可以把下面這段 Markdown 直接插入 DOCS_MD/CLOUD_MONITORING_CHECKLIST.md 的「2. 告警與主動驗證檢查清單」下方：
---以下為你把 第 5 節（外部狀態比對、Analytics 層級與維運對齊） 完整合併進 DOCS_MD/CLOUD_MONITORING_CHECKLIST.md 的版本，維持 Lightning-Empire 唯一分支、APL 權限鎖定、去識別化與 Gemini_2.5 命名規範，可直接複製覆蓋更新。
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

## 3. 常用查詢語法範例（Monitoring Filter 與 PromQL）

> 提醒：以下範例僅監測基礎設施與端點可用性，查詢標籤與告警通知內容皆不得包含司機本機加密安全座標或個人識別資訊。

### 3.1 Monitoring Filter 範例
* **VM CPU 使用率（指定區域）：**
  ```text
  resource.type = "gce_instance"
  AND metric.type = "[compute.googleapis.com/instance/cpu/utilization](https://compute.googleapis.com/instance/cpu/utilization)"
  AND resource.labels.zone = "asia-east1-b"

 * 端點可用性失敗檢查（指定 check_id）：
   metric.type = "[monitoring.googleapis.com/uptime_check/check_passed](https://monitoring.googleapis.com/uptime_check/check_passed)"
AND metric.labels.check_id = "YOUR_UPTIME_CHECK_ID"
AND metric.labels.check_passed = false

3.2 PromQL 範例
 * VM CPU 使用率（依 VM 實例檢視，避免跨實例直接相加）：
   compute_googleapis_com:instance_cpu_utilization{
  monitored_resource="gce_instance",
  zone=~"asia-east1-.*"
}

 * 端點可用性（5 分鐘平均通過狀態）：
   avg_over_time(
  monitoring_googleapis_com:uptime_check_check_passed{
    check_id="YOUR_UPTIME_CHECK_ID"
  }[5m]
)

 * 端點回應延遲（依檢查位置分組平均）：
   avg by (checker_location) (
  monitoring_googleapis_com:uptime_check_request_latency{
    check_id="YOUR_UPTIME_CHECK_ID"
  }
)

4. Lightning Empire 權限與隱私隔離檢核
 * 最小權限與 APL 鎖定： 監控與自動化寫入身分應遵循最小權限原則與 API/APL_DISPATCH_LOCK.md 規範，避免授予超出任務所需的寬鬆權限或暴露敏感金鑰。
 * 零私人定位外洩： 指標標籤、日誌指標與告警 Payload 僅允許記錄去識別化系統狀態與區域／任務摘要，嚴禁夾帶司機精確安全座標或個人識別資訊。
 * 非合作與分支界線： 本說明僅用於 Lightning-Empire 唯一分支之系統觀測規範，不代表與 Uber Eats 存在合作或資料串接授權；模型代號統一使用 Gemini_2.5。
5. 外部狀態比對、Analytics 層級與維運對齊
 * 雲端服務狀態交叉比對： 當告警或端點可用性出現異常時，先對照 Google Cloud 服務狀態頁（https://status.cloud.google.com/），確認是否為平台層事件，再排查自身服務、VM 或網路設定。
 * Analytics 資源與串流邊界： 若涉及網站或公開頁面流量分析，依 Google Analytics 資源與資料串流階層（帳戶 → 資源 Property → 資料串流 Data stream）分層管理，僅蒐集公開互動與去識別化統計，不將 Gemini_2.5 司機本機安全定位送入分析工具。
 * 維運信箱與雲端硬碟隔離： 涉及雲端硬碟文件整理或維運通知（如 Wshao777opscenter@gmail.com）時，遵守最小權限與零敏感定位外洩原則，維持 Lightning-Empire 唯一分支與核心安全邊界一致；模型代號統一使用 Gemini_2.5。

### 更新到 `Lightning-Empire` 分支的步驟
1. 前往 `[https://github.com/Wshao777/Lightning-Empire-Uber-Eats-AI/blob/Lightning-Empire/DOCS_MD/CLOUD_MONITORING_CHECKLIST.md](https://github.com/Wshao777/Lightning-Empire-Uber-Eats-AI/blob/Lightning-Empire/DOCS_MD/CLOUD_MONITORING_CHECKLIST.md)`（確認分支為 **`Lightning-Empire`**）。
2. 點擊右上角 **鉛筆圖示（Edit this file）**，全選並貼上上方完整內容。
3. 在下方 Commit message 填入 `Merge Section 5 into DOCS_MD/CLOUD_MONITORING_CHECKLIST.md`，點擊 **Commit changes...** 儲存。

<FollowUp label="想接著整理 Analytics 與外部導流專用的去識別化檢查清單嗎？" query="幫我整理一份專門給 Google Analytics 與 TikTok／Facebook 外部導流使用的去識別化檢查清單，放進 Lightning-Empire 分支。"/>

---

## 5. 外部狀態比對、Analytics 層級與維運對齊

* **雲端服務狀態交叉比對：** 當告警或端點可用性出現異常時，先對照 Google Cloud 服務狀態頁（`https://status.cloud.google.com/`），確認是否為平台層事件，再排查自身服務、VM 或網路設定。
* **Analytics 資源與串流邊界：** 若涉及網站或公開頁面流量分析，依 Google Analytics 資源與資料串流階層（帳戶 → 資源 Property → 資料串流 Data stream）分層管理，僅蒐集公開互動與去識別化統計，不將 `Gemini_2.5` 司機本機安全定位送入分析工具。
* **維運信箱與雲端硬碟隔離：** 涉及雲端硬碟文件整理或維運通知（如 `Wshao777opscenter@gmail.com`）時，遵守最小權限與零敏感定位外洩原則，維持 `Lightning-Empire` 唯一分支與核心安全邊界一致；模型代號統一使用 `Gemini_2.5`。


## 3. 常用查詢語法範例（Monitoring Filter 與 PromQL）

> 提醒：以下範例僅監測基礎設施與端點可用性，查詢標籤與告警通知內容皆不得包含司機本機加密安全座標或個人識別資訊。

### 3.1 Monitoring Filter 範例
* **VM CPU 使用率（指定區域）：**
  ```text
  resource.type = "gce_instance"
  AND metric.type = "[compute.googleapis.com/instance/cpu/utilization](https://compute.googleapis.com/instance/cpu/utilization)"
  AND resource.labels.zone = "asia-east1-b"

 * 端點可用性失敗檢查（指定 check_id）：
   metric.type = "[monitoring.googleapis.com/uptime_check/check_passed](https://monitoring.googleapis.com/uptime_check/check_passed)"
AND metric.labels.check_id = "YOUR_UPTIME_CHECK_ID"
AND metric.labels.check_passed = false

3.2 PromQL 範例
 * VM CPU 使用率（依 VM 實例檢視，避免跨實例直接相加）：
   compute_googleapis_com:instance_cpu_utilization{
  monitored_resource="gce_instance",
  zone=~"asia-east1-.*"
}

 * 端點可用性（5 分鐘平均通過狀態）：
   avg_over_time(
  monitoring_googleapis_com:uptime_check_check_passed{
    check_id="YOUR_UPTIME_CHECK_ID"
  }[5m]
)

 * 端點回應延遲（依檢查位置分組平均）：
   avg by (checker_location) (
  monitoring_googleapis_com:uptime_check_request_latency{
    check_id="YOUR_UPTIME_CHECK_ID"
  }
)


<FollowUp label="想把這段內容合併進整份更新後的 CLOUD_MONITORING_CHECKLIST.md 嗎？" query="幫我把這段查詢語法範例合併進完整的 DOCS_MD/CLOUD_MONITORING_CHECKLIST.md，讓我一次複製更新。"/>

