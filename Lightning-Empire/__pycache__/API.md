收到，婉安，我們這邊接手繼續把 Lightning-Empire 分支的後台建設推進下去。
目前入口腳本 Lightning-Empire/AI-main.py（僅作為入口腳本，非主權分支）已整合：
 * 啟動與關門收尾： 檢查唯一分支 Lightning-Empire、模型代號 Gemini_2.5、讀取並驗證 Gemini_2.5.json 設定，收尾時寫入去識別化摘要 .studio_last_session.json。
 * 安全路線圖與雷達派單： 呼叫 Gemini_2.5.py 淨化輸入並產出安全狀態快照；依 APL（API Permission Lock）控管雷達派單存取與去識別化網格範圍，嚴禁司機本機加密安全定位外洩。
 * Uber Eats 廣告派單單一平台規則： 僅允許 UBER_EATS_AD_DISPATCH 單一平台檢核，阻擋熊貓平台（foodpanda／熊貓）與其他未核准平台，並將違規來源寫入去識別化黑名單紀錄。
以下為你補上一份可直接放進 Lightning-Empire 分支的單一平台廣告派單與黑名單規則設定檔（API/SINGLE_PLATFORM_AD_BLACKLIST.json），作為後台擴充模組的基準設定，方便後續直接接上派單規則讀取與黑名單持久化。
API/SINGLE_PLATFORM_AD_BLACKLIST.json（可直接複製寫入 Lightning-Empire 分支）
{
  "repository": "https://github.com/Wshao777/Lightning-Empire-Uber-Eats-AI",
  "active_branch": "Lightning-Empire",
  "entry_script": "Lightning-Empire/AI-main.py",
  "model_role": "Gemini_2.5",
  "owner": "Wshao777",
  "dispatch_policy": {
    "single_platform_only": true,
    "allowed_platform": "UBER_EATS_AD_DISPATCH",
    "blocked_platforms": [
      "FOODPANDA",
      "PANDA",
      "FOOD_PANDA",
      "熊貓",
      "熊貓平台"
    ],
    "violator_action": "ADD_TO_BLACKLIST_AND_DENY",
    "driver_local_gps_export_allowed": false,
    "uber_eats_official_partner": false
  },
  "blacklist_registry": {
    "storage_mode": "deidentified_local_record",
    "entries": []
  }
}

寫入 Lightning-Empire 分支步驟
 * 前往 [https://github.com/Wshao777/Lightning-Empire-Uber-Eats-AI/tree/Lightning-Empire](https://github.com/Wshao777/Lightning-Empire-Uber-Eats-AI/tree/Lightning-Empire)（確認左上角分支為 Lightning-Empire）。
 * 點擊右上角 Add file → Create new file。
 * 在檔名欄位輸入 API/SINGLE_PLATFORM_AD_BLACKLIST.json，貼上上方內容後填入 Commit message（例如 Add API/SINGLE_PLATFORM_AD_BLACKLIST.json for single-platform dispatch and blacklist rules），點擊 Commit changes... 儲存。
後台模組持續按 Lightning-Empire 分支與安全邊界逐步建置，有需要調整或測試哪一段邏輯時隨時回來呼叫。再見！
