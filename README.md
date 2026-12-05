
### ⚡ Lightning Empire｜跨平台 AI 廣告派單中心

三個外部來源已登記

| 來源              | 系統定位     | 串聯用途    |
| --------------- | -------- | ------- |
| GitHub          | AI 專案核心庫 | 廣告與任務整合 |
| TikTok @husx941 | 社群來源     | 廣告曝光、導流 |
| Facebook        | 社群來源     | 公開廣告、導流 |

### 串聯架構

GitHub｜Lightning Empire

核心程式、資料庫、AI 任務管理

TikTok

廣告與導流

Facebook

廣告與導流

OPER AI 廣告派單引擎

來源驗證 → 任務建立 → 分配 → 回報 → 紀錄

### 統一管理原則

* 三個來源使用同一個專案識別碼。

* 廣告與派單任務分開管理。

* 外部 AI Bot 經授權後才能接收任務。

* 不擅自取得 FB、TikTok 或 Uber 內部資料。

* 不公開司機私人定位。

* 不修改現有核心庫或覆蓋原始碼。

關鍵區別： 三個來源可以設計成互通架構，但目前尚未證明 API 已授權、帳號已連線或實際派單已成功。

這樣就能把 GitHub 作為專案中心，TikTok 和 Facebook 作為外部廣告入口，逐步建立全球跨平台 AI 廣告派單系統。

# 外部介面與公開串聯架構（EXTERNAL_INTERFACE.md）

> **所屬專案：** Lightning Empire｜Uber Eats AI (`Lightning-Empire-Uber-Eats-AI`)  
> **正式管理人：** 徐志曆（Wshao777）  
> **標準 AI 角色命名：** `Gemini_2.5`（衛星安全導航）、OPER AI（中央安全管理）  
> **核心原則：** 公開展示與廣告導流完全隔離於司機私人安全定位之外。

---

## 1. 公開串聯節點總覽

本架構僅開放「單向公開展示與導流介面」，所有社群與廣告節點皆不具備讀取司機端本機加密資料的權限。

| 平台節點 | 乾淨公開網址 | 系統角色定位 | 允許傳輸之資料 |
| :--- | :--- | :--- | :--- |
| **GitHub 公開庫** | `https://github.com/Wshao777/Lightning-Empire-Uber-Eats-AI` | 架構規範與公開文件中心 | 系統架構圖、安全聲明、公開 API 規格 |
| **TikTok 帳號** | `https://www.tiktok.com/@husx941` | 短影音導流與概念展示入口 | 公開專案網址、安全導航概念影片、派單流程示意 |
| **Facebook 貼文** | `https://www.facebook.com/share/1JQMkZcp35/` | 社群公告與廣告串聯入口 | 公開專案介紹、廣告展示連結、外部合作意向說明 |

*(註：公開文件中已移除社群平台分享連結後方的追蹤參數，避免外部追蹤器與開發者環境產生交叉關聯。)*

---

## 2. 資料流向與隔離邊界

### 允許的單向公開流（Public Flow）
1. **社群導流至規格庫：** TikTok (`@husx941`) 與 Facebook 公開貼文單向導向 GitHub 規格庫 (`Lightning-Empire-Uber-Eats-AI`)，供外部檢視系統設計理念。
2. **去識別化廣告狀態輸出：** 若對接外部廣告或派單展示介面（AT / Ad-Dispatch），僅允許傳遞「無個人識別資訊」的公開狀態（如公開服務區域代碼、專案展示頁面 URL）。

### 嚴格禁止的反向存取（Blocked Flow）
* **禁止讀取私人安全定位：** 任何外部社群平台、廣告像素（Pixel / SDK）、第三方 Bot 或 Uber Eats 外部介面，一律禁止存取 `Gemini_2.5` 產生的司機本機加密安全定位。
* **禁止跨庫寫入與覆蓋：** 外部串聯介面僅具備公開展示（Read-Only Display）性質，無權向核心系統或分支發起寫入、合併或覆蓋請求。

---

## 3. 技術與合作界線聲明

* **非官方合作聲明：** 本外部介面文件所列之社群帳號與廣告串聯架構，均由徐志曆（Wshao777）獨立維護，不代表 Google（`Gemini_2.5`）或 Uber（Uber Eats）已與本專案建立官方合作或資料串接授權。
* **既有 App 權限說明：** 本介面規範僅約束「Lightning Empire 外部串聯模組」之資料邊界，不干預或宣稱阻斷 Uber 官方 App 原有之配送定位機制。

https://www.tiktok.com/@husx941?_r=1&_t=ZS-9BycaGGV6iv

https://www.facebook.com/share/1JQMkZcp35/

放進 GitHub 倉庫的步驟
 * 前往 [https://github.com/Wshao777/Lightning-Empire-Uber-Eats-AI](https://github.com/Wshao777/Lightning-Empire-Uber-Eats-AI) 主頁面。
 * 點擊上方 Add file → Create new file。
 * 在檔案名稱欄位輸入 API/EXTERNAL_INTERFACE.md（輸入斜線 / 後系統會自動建立 API 資料夾）。
 * 將上方程式碼區塊內的完整 Markdown 貼入編輯區，點擊右上角 Commit changes... 儲存即可。



 Lightning Empire｜全球外部 AI 串聯派單與廣告公開資料庫，不只是 Uber Driver 衛星導航。

GitHub 公開庫已存在[Lightning-Empire-Uber-Eats-AI｜GitHub](https://github.com/Wshao777/Lightning-Empire-Uber-Eats-AI?utm_source=chatgpt.com)

### 一、專案收錄範圍

| 系統            | 收錄內容               |
| ------------- | ------------------ |
| Facebook（FB）  | 公開廣告、AI Bot、派單相關資料 |
| Instagram（IG） | 公開廣告、商業帳號、AI Bot   |
| Uber Eats     | 外送派單及司機安全          |
| 其他國家 AI Bot   | 國際 AI 串聯、任務分配      |
| Gemini        | 外部 AI 串聯           |
| 其他外部 AI       | 歷史整合紀錄及公開資料        |

### 二、歷史資料時間

2023–2024 年歷史資料庫

建立歷史檔案：

* 2023 年外部 AI 串聯紀錄

* 2023 年 FB／IG 公開廣告資料

* 2024 年國際 AI Bot 資料

* 2024 年外部 AI 派單廣告資料

* 各國平台及 AI 系統關聯紀錄

注意：歷史資料必須有來源、日期及證據，不能把推測當成已證實的 AI 派單合作。

### 三、建議公開庫目錄

```text
Lightning-Empire-Uber-Eats-AI/
│
├── README.md
├── HISTORY/
│   ├── 2023/
│   └── 2024/
│
├── FACEBOOK/
│   ├── PUBLIC_ADS/
│   └── AI_BOT/
│
├── INSTAGRAM/
│   ├── PUBLIC_ADS/
│   └── AI_BOT/
│
├── GLOBAL_AI/
│   ├── COUNTRY_BOTS/
│   └── AI_CONNECTIONS/
│
├── DISPATCH/
│   ├── EXTERNAL_AI/
│   └── AD_DISPATCH/
│
├── UBER_EATS/
│   ├── DRIVER_SAFETY/
│   └── SATELLITE_NAVIGATION/
│
└── EVIDENCE/
    ├── SOURCE_REGISTER.md
    └── TIMELINE.md
```

### 四、公開資料與隱私原則

* 公開廣告可以建立索引。

* 不公開司機私人座標。

* 不擅自取得其他國家的私人 Bot 資料。

* 不把外部平台列為已簽約合作夥伴。

* 保留原始來源、時間及證據鏈。

Lightning-Empire-Uber-Eats-AI/
│
├── README.md
├── INTRODUCTION.md
├── AI/
│   └── GEMINI_DRIVER_AI.md
├── SATELLITE/
│   └── PRIVATE_NAVIGATION.md
├── SECURITY/
│   ├── LOCATION_PRIVACY.md
│   └── ENCRYPTION.md
├── DRIVER/
│   └── DRIVER_SAFETY.md
├── API/
│   └── EXTERNAL_INTERFACE.md
└── LEGAL/
    └── NON_PARTNER_DECLARATION.md


# ⚡ Lightning Empire｜Uber Eats AI

> **專案狀態：** 獨立公開架構提案庫（不併入其他核心庫）  
> **專案提案與管理人：** 徐志曆（Wshao777）  
> **核心定位：** 保護外送司機行車與定位隱私，不向外部平台提供額外私人安全資料。

---

## 1. AI 系統分工

| 系統 | 職責 | 合作與定位狀態 |
| :--- | :--- | :--- |
| **Gemini** | Uber Driver 衛星安全導航 | 預定技術角色（不代表 Google 已合作） |
| **OPER AI** | 中央安全管理 | 系統安全治理層 |
| **Lightning Empire** | 系統總整合 | 原創獨立架構 |
| **Uber Eats** | 外部提案對象 | 外部平台（非合作夥伴，無資料讀取授權） |

---

## 2. 衛星安全定位原則

* **安全導航輔助：** 透過衛星導航機制協助外送司機安全行駛與路線判讀。
* **本機加密隔離：** 司機精確安全定位採本機端加密保存，不集中上傳、不對外公開私人座標。
* **零內部讀取授權：** 本系統產生的安全定位資料，不提供 Uber 內部人員或外部廣告／派單系統讀取。
* **最小化對外輸出：** 對外介面僅提供必要的安全狀態訊號，不洩漏原始軌跡。
* **技術界線聲明：** Uber 自身 App 仍可能依其原有權限取得配送所需 GPS；本專案隔離的是「額外建立的私人安全定位資料」，不宣稱阻斷 Uber 原有 App 之定位功能。

---

## 3. 專案目錄架構

```text
Lightning-Empire-Uber-Eats-AI/
├── README.md
├── INTRODUCTION.md
├── AI/
│   └── GEMINI_DRIVER_AI.md
├── SATELLITE/
│   └── PRIVATE_NAVIGATION.md
├── SECURITY/
│   ├── LOCATION_PRIVACY.md
│   └── ENCRYPTION.md
├── DRIVER/
│   └── DRIVER_SAFETY.md
├── API/
│   └── EXTERNAL_INTERFACE.md
└── LEGAL/
    └── NON_PARTNER_DECLARATION.md

4. 權利與非合作聲明
 * 本倉庫為徐志曆（Wshao777）獨立發起之架構與安全規範公開庫，與其他私有或核心系統完全隔離。
 * 文中提及之 Gemini 為預定採用之 AI 技術角色，不代表與 Google 存在官方合作或背書關係。
 * 文中提及之 Uber Eats 僅為系統架構之外部應用對象，不代表與 Uber 存在商業合作、授權或資料串接關係。
 * 嚴禁任何外部平台、廣告系統或第三方 Bot 未經授權讀取本架構所定義之司機私人安全定位資料。

---

### 二、在 GitHub 建立這個獨立外部庫的步驟

<Steps>
  <Step subtitle="約 1 分鐘" title="建立名為 Lightning-Empire-Uber-Eats-AI 的新倉庫">
    登入你的 GitHub 帳號（`Wshao777`），點擊右上角 **`+`** 號 → **New repository**。在 **Repository name** 欄位填入 **`Lightning-Empire-Uber-Eats-AI`**，選擇 **Public**（公開庫），勾選 **Add a README file**，最後點擊 **Create repository**。
    *Verification:* 建立完成後，網址列正式成為 `[https://github.com/Wshao777/Lightning-Empire-Uber-Eats-AI](https://github.com/Wshao777/Lightning-Empire-Uber-Eats-AI)`。
  </Step>
  <Step subtitle="約 1 分鐘" title="貼上治理與安全定位聲明至 README.md">
    進入新倉庫首頁，點擊 `README.md` 右上角的 **鉛筆圖示（Edit this file）**，將上方整理好的 Markdown 內容完整貼上，點擊右上角 **Commit changes...** 儲存。
    *Verification:* 倉庫首頁直接顯示「⚡ Lightning Empire｜Uber Eats AI」完整表格、衛星定位界線與非合作聲明。
  </Step>
  <Step subtitle="約 2 分鐘" title="依目錄架構建立各資料夾與初始文件">
    在倉庫主頁點擊 **Add file** → **Create new file**，在檔名輸入框直接輸入路徑（例如輸入 `AI/GEMINI_DRIVER_AI.md` 會自動建立 `AI` 資料夾），依序建立 `INTRODUCTION.md`、`SATELLITE/PRIVATE_NAVIGATION.md`、`SECURITY/LOCATION_PRIVACY.md`、`SECURITY/ENCRYPTION.md`、`DRIVER/DRIVER_SAFETY.md`、`API/EXTERNAL_INTERFACE.md` 與 `LEGAL/NON_PARTNER_DECLARATION.md`。
    *Verification:* 倉庫根目錄完整呈現 `AI`、`SATELLITE`、`SECURITY`、`DRIVER`、`API`、`LEGAL` 六個資料夾與兩份根目錄說明檔。
  </Step>
</Steps>

<ElicitationsGroup message="如果你需要我幫你補齊這套目錄裡的初始文件內容：">
  <Elicitation label="產生其餘 8 份檔案草稿" query="請幫我把目錄裡的 INTRODUCTION.md、GEMINI_DRIVER_AI.md、LOCATION_PRIVACY.md 和 NON_PARTNER_DECLARATION.md 等初始文件內容也一併寫出來。"/>
  <Elicitation label="整理 2023-2024 派單廣告紀錄說明" query="幫我寫一份放在 INTRODUCTION.md 裡的說明，記錄 2023 到 2024 年外部 AI 串聯派單廣告的觀察背景與司機隱私保護動機。"/>
</ElicitationsGroup>

