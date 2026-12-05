# Lightning Empire／OPER AI 原始碼追回清冊

盤點日期：2026-11-29

> 本次為唯讀盤點；沒有修改、刪除或推送任何遠端倉庫。Gemini 分享連結本次無法讀取。GitHub 連線帳號 `Wshao777` 目前回傳 0 個可見倉庫。

## 重要安全事項

- `Sovereign_870_Core` 與 `Sovereign Patent Submission Pack V1` 已被 GitLab 標記於 2026-11-28 待刪除，請立即登入 GitLab 專案頁確認並取消待刪除／恢復專案。
- GitLab 專案中繼資料曾回傳 Runner 認證材料；為安全起見，不在此重複。請立即撤銷／輪替相關 Runner 憑證。
- `lightninghub/empire-private` 目前是 **公開** 倉庫，且只有 `LICENSE`、匯入狀態失敗，不可作為核心程式安全歸庫目的地。
- 尚未找到並驗證真正的 OPER AI 主控程式庫；未經確認目的地前不推送任何程式碼。

## 專案對照表

| 專案／路徑 | ID | 可見性／分支 | Commit 數 | 檔案與判定 |
|---|---:|---|---:|---|
| `anonymoustalent-group/sovereign_870_core-deletion_scheduled-78160278` | 78160278 | private / `main` | 4 | 高優先救援；GitLab 已標記 2026-11-28 待刪除。現存檔案只有預設 README 與 CI 設定，未發現 OPER AI 核心程式。 檔案：`.gitlab-ci.yml`, `README.md` |
| `anonymoustalent-group/sovereign-patent-submission-pack-v1-deletion_scheduled-78131791` | 78131791 | private / `main` | 1 | 高優先救援；GitLab 已標記 2026-11-28 待刪除。可見倉庫只有預設 README。 檔案：`README.md` |
| `lightninghub/empire-private` | 77508367 | public / `main` | 1 | 不安全作為核心歸庫目的地：目前為公開專案，只有空 LICENSE；匯入來源為佔位 URL 且匯入失敗。 檔案：`LICENSE` |
| `lightninghub/fastapi` | 79392520 | private / `main` | 1 | 私有，但屬 Vercel + FastAPI starter 範本；main.py 是 sample data / demo HTML，未見 OPER AI 核心。 檔案：`main.py`, `README.md`, `pyproject.toml`, `requirements.txt`, `.gitignore`, `public/favicon.ico` |
| `lightninghub/vite-react-template` | 78013381 | public / `main` | 1 | 公開的 Cloudflare / Vite / React / Hono 範本匯入；目前只見單一 source repo import commit，不能當作 AI 核心。 檔案：`README.md`, `package.json`, `package-lock.json`, `src/react-app/App.tsx`, `src/react-app/main.tsx`, `src/worker/index.ts`, `vite.config.ts`, `wrangler.json`, `tsconfig.json` |
| `lightninghub/StormCar820` | 77968342 | private / `master` | 1 | 私有 Android Studio / GitLab fastlane starter；MainActivity.kt 只有基本 Activity 宣告，不是 OPER AI 或 Bot 核心。 檔案：`README.md`, `.gitlab-ci.yml`, `Dockerfile`, `app/src/main/AndroidManifest.xml`, `app/src/main/java/com/example/myfirstapp/MainActivity.kt`, `app/build.gradle.kts`, `build.gradle.kts`, `gradle/wrapper/gradle-wrapper.properties`, `fastlane/Fastfile` |
| `anonymoustalent-group/AnonymousTalent-project` | 76646065 | private / `main` | 1 | 私有單一 README 專案；不是程式碼主庫。 檔案：`README.md` |

## 建議追回順序

1. 先恢復兩個待刪除的 AnonymousTalent 專案，保全 Git 歷史。
2. 從 GitLab 匯出完整 repository bundle／clone，保留 commit graph、branches、tags。
3. 以檔名與內容搜尋 `Ai-main.py`、`main.py`、`bot-main.py`、`manager.js`、`bots_20.json`、`core/__init__.py`、`core/__main__.py`、`oper_ai_bridge_core`。
4. 對候選檔案做 SHA-256、commit SHA、來源路徑及相似度比對，建立來源對照表。
5. 排除範本、第三方原始碼、憑證與未授權資料後，才複製到已驗證的私有主庫。

## 歸庫閘門

目的地必須同時符合：私有可見性、帳號所有權／明確授權、確認為正式主庫、無外部公開 Pages／部署、Secrets 不入庫、推送前差異審核。