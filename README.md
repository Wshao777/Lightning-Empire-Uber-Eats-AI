# Lightning Empire｜本機溫度情境模擬

本 Repository 的目前展示方向是**本機溫度與室內氣候情境模擬**。不做外送派單，不連接 Uber Driver、Uber Eats、foodpanda 或其他平台；也不連接硬體、天氣服務、雲端或付費 API。

> **重要範圍說明：** 這是一個用於展示室內溫度變化與設定值控制概念的模擬器，不會控制真實設備，也不能控制天氣或全球氣候變遷。畫面中的數值是合成示例，不是預報、工程保證或節能承諾。

## 開始使用

需要 Python 3（僅用來啟動本機靜態伺服器，不需安裝套件）：

```bash
python -m http.server 8000 --directory prototype
```

瀏覽器開啟 `http://localhost:8000`，調整室內溫度、目標溫度、室外情境及保溫係數，再按「執行情境模擬」。也可直接打開 `prototype/index.html`。

## 目前展示內容

- 單一室內空間的初始溫度與目標設定值。
- 合成室外溫度、情境時長與保溫係數。
- 以簡化、可閱讀的本機公式模擬逐時溫度變化。
- 顯示模擬結果和設定值差距；不輸出設備控制命令。

## 專案角色

**專案發起人暨系統架構負責人**（Project Founder & Systems Architecture Lead）。這是專案角色描述，不代表政府、軍方、外送平台或任何外部機構職權、任命、合作或背書。

## 舊派單原型

本專案已停止以派單、廣告派單、Uber Driver 或 foodpanda 整合作為開發方向。舊的派單入口與規格已標示為停用，不應作為可執行產品或外部服務使用。此 Repository 不包含平台授權，也不會操作真實訂單或司機帳戶。

## 販售與核心程式

此公開原型只展示基本介面與簡化公式；請勿把它描述成能改變天氣或全球氣候的產品。若你有尚未公開的商業核心，應先由你自行決定其授權與公開範圍；本次提交沒有新增金流、支付或第三方服務，也不代表有任何款項收入。
# ⚡ Lightning Empire｜專案圖片展示

## 1. Telegram 系統紀錄
![Telegram Screenshot](./assets/Screenshot_20261206_221155_Telegram.jpg)

## 2. Lightning Empire 系統圖片
![Lightning Empire System](./assets/file_0000000008348209bb9cf222f71048e4.png)

## 3. Grok AI 開發紀錄
![Grok Development](./assets/grok_1796442269204.jpg)

## 4. OPER AI 官方橫幅
![Lightning Empire OPER AI Banner](./assets/lightning-empire-oper-ai-banner.png)
