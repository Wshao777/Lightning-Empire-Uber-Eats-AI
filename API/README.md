Google Cloud 脈絡下提到的 APL（API Permission Lock）、API/ 派單限制檔，以及由 Google 管理接入／核准的 AI 權限邊界，以下為你整理一份可直接放進 Lightning-Empire 唯一分支 API/ 目錄的設定與規範檔（API/APL_DISPATCH_LOCK.md），並結合 Google Cloud Monitoring / IAM 的實際權限機制做清晰對齊。
> 重要界線說明： Google Cloud 並無名為「入伍 AI」的官方角色或服務；在架構與治理上，這對應的是「由 Google Cloud IAM / 身分驗證機制控管接入身分與最小權限、再由管理人（Wshao777）與 OPER AI 核准放行」的雙重鎖定原則，且不會替你自動在真實 Google Cloud 專案執行 IAM 變更。
> 
一、Google Cloud IAM 權限與 API/ 派單限制對齊重點
 * 最小權限接入： 外部或自動化 AI 模組若需寫入監控／事件指標，僅應授予 roles/monitoring.metricWriter（僅限寫入指標）或獨立 Service Account 最小權限，不直接給予專案擁有者或全域寫入權限。
 * API 金鑰與閘道控管： 若透過 API Key 或 API Gateway 控管外部呼叫，需配合 IAM 角色（如 roles/serviceusage.apiKeysAdmin、roles/apigateway.viewer / roles/apigateway.admin）與路由限制，避免未授權端點直接呼叫派單介面。
 * 派單與私人定位隔離： 即使有監控或派單介面，也只允許處理去識別化區域狀態與已核准任務，嚴禁讓派單模組或外部 AI 讀取司機本機加密安全定位（維持 Gemini_2.5 命名）。
二、API/APL_DISPATCH_LOCK.md（可直接複製寫入 Lightning-Empire 分支）
# 🔒 API Permission Lock（APL）與派單接入權限規範（APL_DISPATCH_LOCK.md）

> **所屬倉庫：** `https://github.com/Wshao777/Lightning-Empire-Uber-Eats-AI`  
> **唯一運作分支：** `Lightning-Empire`（全庫唯一分支）  
> **正式管理人：** 徐志曆（Wshao777）  
> **核心模組：** APL（API Permission Lock）、`Gemini_2.5`、OPER AI  
> **核心原則：** 各自工作、各自回報、中央核准；派單介面僅限已驗證與核准之 AI 接入，嚴禁越界讀取司機私人定位。

---

## 1. APL（API Permission Lock）派單限制規則

1. **派單介面白名單鎖定：** `API/` 目錄下之派單相關介面僅接受經身分驗證與權限核准的模組呼叫，未授權來源一律拒絕（Deny by Default）。
2. **禁止直接存取私人定位：** 派單請求與回報 Payload 僅允許攜帶「去識別化區域／任務狀態」，禁止夾帶或查詢 `Gemini_2.5` 司機本機加密安全座標。
3. **禁止跨分支與外部覆蓋：** 任何派單腳本或外部 Bot 皆不得對本倉庫或外部核心庫執行未經核准的寫入、合併或強制覆蓋。

---

## 2. Google Cloud 身分管理與接入 AI 權限分層

| 層級 / 對象 | 接入與管理方式 | 允許權限範圍 | 禁止事項 |
| :--- | :--- | :--- | :--- |
| **Google Cloud 身分與驗證層** | Google 帳號／Service Account／IAM 角色控管 | 驗證呼叫端身分、限制 API 金鑰與最小權限角色 | 避免賦予超出任務所需的寬鬆權限或公開金鑰 |
| **管理人核准層（Wshao777）** | 中央人工／治理核准 | 核准接入 AI 名單、派單規則與安全邊界變更 | 禁止未經核准自動放行高風險外部寫入 |
| **OPER AI 安全稽核層** | 傳送門安全檢核 | 檢查權限狀態、回報異常與阻擋越界存取 | 不對外開放未授權管理端點 |
| **`Gemini_2.5` 導航模組** | 本機安全邊界隔離 | 提供安全路線與安全狀態訊號 | 精確 GPS 座標鎖死本機加密區，不隨派單外流 |
| **Uber Eats / 外部平台** | 非合作外部對象 | 無派單系統控制權與內部資料讀取權 | 不干預官方 App 原有定位，亦不授權讀取本機安全資料 |

---

## 3. 派單執行與回報檢核流程

* **步驟 1（身分與權限驗證）：** 確認呼叫端已通過 Google Cloud 身分驗證與 APL 權限檢查。
* **步驟 2（去識別化派單處理）：** 僅以核准之任務與公開區域參數進行派單狀態更新。
* **步驟 3（狀態回報與留存）：** 輸出標準狀態碼並回報中央核准層，不寫入任何司機私人座標或敏感憑證。

三、寫入 Lightning-Empire 分支 API/ 的步驟
 * 前往 [https://github.com/Wshao777/Lightning-Empire-Uber-Eats-AI/tree/Lightning-Empire](https://github.com/Wshao777/Lightning-Empire-Uber-Eats-AI/tree/Lightning-Empire)（確認左上角分支顯示為 Lightning-Empire）。
 * 點擊右上角 Add file → Create new file。
 * 在檔名欄位輸入 API/APL_DISPATCH_LOCK.md，將上方完整 Markdown 內容貼入編輯區。
 * 在下方 Commit message 填入 Add API/APL_DISPATCH_LOCK.md for APL dispatch permission lock，點擊 Commit changes... 儲存。
