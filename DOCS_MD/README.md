 「法律聲明、合規認證、Markdown 規範」 以及 「Facebook、TikTok、YouTube AI 新聞頻道運作」 的標準目錄資料夾架構，同時嚴格落實公開展示與核心隔離、AI 內容揭露標示（2026 年三大平台皆有強制或自動化的 AI 生成標示與來源中繼資料規範）以及統一使用 Gemini_2.5 的命名規則。
一、建議建立的資料夾與檔案樹狀結構
Lightning-Empire-AI-News-Hub/
│
├── README.md                                  # 專案總覽、分支隔離原則與導覽索引
├── LICENSE                                    # 程式碼與架構開源授權（MIT / Apache 2.0）
│
├── LEGAL/                                     # 【法律與非合作界線】
│   ├── NON_PARTNER_DECLARATION.md             # 非合作夥伴與商標歸屬聲明（Uber Eats / Google / 社群平台）
│   ├── COPYRIGHT_AND_LICENSE.md               # 原創內容著作權與新聞引用授權範圍
│   └── PRIVACY_AND_DATA_BOUNDARY.md           # 隱私隔離與零敏感資料外洩聲明
│
├── CERTIFICATION/                             # 【合規認證與平台 AI 標示規範】
│   ├── AI_DISCLOSURE_POLICY.md                # Facebook / TikTok / YouTube AI 生成內容揭露與標示標準
│   ├── SYSTEM_AUDIT_LOG.md                    # 系統安全、分權隔離與內容原創性自檢認證紀錄
│   └── PROVENANCE_METADATA.md                 # 內容來源追溯與水印（SynthID / C2PA）驗證規格
│
├── DOCS_MD/                                   # 【Markdown 文件標準與技術規格】
│   ├── MARKDOWN_STYLE_GUIDE.md                # 全庫 Markdown 格式、命名規範（統一 Gemini_2.5）與防呆規則
│   └── WORKFLOW_ARCHITECTURE.md               # 新聞採集、腳本生成到多平台發布之單向架構圖
│
└── SOCIAL_AI_NEWS/                            # 【Facebook / TikTok / YouTube AI 新聞設置】
    ├── CHANNEL_MATRIX.md                      # 三大平台頻道定位、網址索引與跨平台分流總表
    ├── FACEBOOK/
    │   ├── FB_PAGE_CONFIG.md                  # 粉絲專頁簡介、AI 標示設定與貼文發布規範
    │   └── FB_NEWS_TEMPLATE.md                # Facebook AI 新聞圖文快訊標準 Markdown 模板
    ├── TIKTOK/
    │   ├── TIKTOK_CHANNEL_CONFIG.md           # TikTok 帳號（@husx941）定位、短影音節奏與 AI 標籤規則
    │   └── TIKTOK_SCRIPT_TEMPLATE.md          # 短影音新聞腳本、字幕與分鏡結構模板
    └── YOUTUBE/
        ├── YT_CHANNEL_CONFIG.md               # YouTube 頻道定位、長影音／Shorts 分區與 Synthetic 內容揭露設定
        └── YT_VIDEO_TEMPLATE.md               # YouTube 深度 AI 新聞腳本、章節時間軸與資訊欄模板

二、各區塊核心職責與 2026 平台合規重點
| 資料夾名稱 | 負責範圍 | 關鍵設定與合規重點 |
|---|---|---|
| LEGAL/ | 法律與權利邊界 | 明確宣告專案由徐志曆（Wshao777）獨立維護，劃清與外部商業平台（Uber Eats、Google、Meta、TikTok、YouTube）之非合作與非背書界線。 |
| CERTIFICATION/ | 認證與平台標示合規 | 因應 2026 年 Meta（Facebook）、TikTok 與 YouTube 針對 AI 合成／生成內容的強制揭露與自動偵測機制，在此目錄統一規範各頻道上架前的 AI 標示與來源認證標準。 |
| DOCS_MD/ | Markdown 規範與文件 | 統一文件結構、檔案命名規則，並強制鎖定技術角色命名為 Gemini_2.5，防止與舊稱或外部信箱名稱混淆。 |
| SOCIAL_AI_NEWS/ | 三大平台 AI 新聞運作 | 將 Facebook（圖文快訊與社群討論）、TikTok（高節奏短影音）、YouTube（深度解析與 Shorts）拆分為獨立子資料夾，各自維護設定檔與腳本模板，確保多平台發布互不覆蓋。 |
三、在 GitHub 快速建立這套資料夾的步驟
 * 進入你的目標 GitHub 倉庫（或獨立分支）主頁面，點擊右上角 Add file → Create new file。
 * 在檔案名稱輸入框中，直接輸入「資料夾名稱/檔案名稱.md」（例如輸入 LEGAL/NON_PARTNER_DECLARATION.md），輸入斜線 / 的瞬間，GitHub 會自動建立對應的資料夾。
 * 依序建立 CERTIFICATION/AI_DISCLOSURE_POLICY.md、DOCS_MD/MARKDOWN_STYLE_GUIDE.md 以及 SOCIAL_AI_NEWS/CHANNEL_MATRIX.md，在每個檔案填入基礎說明後點擊 Commit changes...，整套資料夾架構就會正式成型。
需要我直接幫你把 CERTIFICATION/AI_DISCLOSURE_POLICY.md（三大平台 AI 標示與合規認證檔）或 SOCIAL_AI_NEWS/CHANNEL_MATRIX.md（FB / TikTok / YouTube AI 新聞總表）的完整 Markdown 內容寫出來嗎？
