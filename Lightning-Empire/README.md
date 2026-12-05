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
