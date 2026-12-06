
# ⚡ Lightning Empire｜Project Image Gallery
### Wshao777 × OPER AI
**專案圖片紀錄・開發歷程・AI 系統整合**

---

## 1. Telegram 系統紀錄

![Telegram System](./assets/Screenshot_20261206_221155_Telegram.jpg)

## 2. Lightning Empire 系統圖片

![Lightning Empire](./assets/file_0000000008348209bb9cf222f71048e4.png)

## 3. Chrome 開發與操作紀錄

### 2026-11-29

![Chrome 053503](./assets/Screenshot_20261129_053503_Chrome.jpg)

![Chrome 053509](./assets/Screenshot_20261129_053509_Chrome.jpg)

![Chrome 053514](./assets/Screenshot_20261129_053514_Chrome.jpg)

![Chrome 053519](./assets/Screenshot_20261129_053519_Chrome.jpg)

![Chrome 053528](./assets/Screenshot_20261129_053528_Chrome.jpg)

![Chrome 053531](./assets/Screenshot_20261129_053531_Chrome.jpg)

### 2026-11-30

![Chrome 011829](./assets/Screenshot_20261130_011829_Chrome.jpg)

![Chrome 011841](./assets/Screenshot_20261130_011841_Chrome.jpg)

![Chrome 011845](./assets/Screenshot_20261130_011845_Chrome.jpg)

## 4. YouTube 開發紀錄

![YouTube](./assets/Screenshot_20261130_033936_YouTube.jpg)

## 5. GitHub 專案紀錄

![GitHub](./assets/Screenshot_20261130_223835_GitHub.jpg)

## 6. ChatGPT AI 協作紀錄

![ChatGPT](./assets/Screenshot_20261201_233732_ChatGPT.jpg)

## 7. Samsung One UI 操作紀錄

![One UI](./assets/Screenshot_20261204_215210_One UI Home.jpg)

## 8. Grok AI 開發紀錄

![Grok 1](./assets/grok_1796442269204.jpg)

![Grok 2](./assets/grok_1796538500548.jpg)

![Grok 3](./assets/grok_1796538750608.jpg)

![Grok 4](./assets/grok_1796538759290.jpg)

---

## 9. OPER AI 官方橫幅

![OPER AI Banner](./assets/lightning-empire-oper-ai-banner.png)

---

## Project Information

- Project: Lightning Empire
- AI Core: OPER AI
- Project Owner: Wshao777
- Repository: Uber_Eats_Driver_Reminder_Bot
- Branch: Lightning-Empire
- Format: Markdown Image Gallery

**All images are project documentation and development records.**

# Lightning Empire｜Python 入口（關門工作室）

## 入口位置
`main.py`

## 安裝
```bash
python -m pip install -r requirements.txt
```

## 本機啟動
```bash
python main.py
```
或：
```bash
uvicorn main:app --host 127.0.0.1 --port 8080
```

開啟：
- 首頁：http://127.0.0.1:8080/
- 健康檢查：http://127.0.0.1:8080/health
- 狀態：http://127.0.0.1:8080/api/status
- API 文件：http://127.0.0.1:8080/docs

## APL 門禁
預設拒絕外部 AI。要測試提案入口，先在本機環境設定：
```bash
export APL_CLIENT_TOKEN='請自行產生的長隨機字串'
export APL_ADMIN_TOKEN='另一組不同的長隨機字串'
```
Android Termux 可使用 `export`；不要把真實 Token 寫進 GitHub、Markdown、截圖或公開日誌。

外部 AI 提案：
`POST /api/ai/submit`，Header `Authorization: Bearer <APL_CLIENT_TOKEN>`。

中央核准：
`POST /api/ai/proposals/{proposal_id}/approve`，Header `Authorization: Bearer <APL_ADMIN_TOKEN>`。

## 安全與功能界線
- 預設只綁定 `127.0.0.1`，不公開到網際網路。
- APL 預設拒絕；未設定 Token 時，外部 AI API 不會接受請求。
- 會拒絕 payload 中的 GPS、精確座標及個人識別欄位。
- 提案狀態只到 `pending_human_approval` 或 `approved_for_manual_review`。
- 提案暫存在記憶體，重啟會清空；尚未接資料庫。
- 不連接 Uber Eats 官方 API、不讀取外送帳戶、不控制真實訂單或司機。
