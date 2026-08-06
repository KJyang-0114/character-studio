# Character Studio

FastAPI 對話資料整理工具。偵測輸入格式、拆出訊息與角色，並回傳一致的 JSON 結構。

![Character Studio pipeline](assets/pipeline.svg)

## 主要功能

- 偵測純文字、LINE HTML、Discord timestamp 與 JSON。
- 以 target name 區分 `target` 與 `user` 訊息。
- 輸出 content、timestamp、sender、message count 與 target count。
- 提供文字上傳、檔案上傳、格式列表與 health endpoint。

## API

| Method | Endpoint | 用途 |
|---|---|---|
| `GET` | `/health` | 服務狀態 |
| `POST` | `/api/analyze/upload` | 上傳對話檔案 |
| `POST` | `/api/analyze/upload/text` | 上傳文字內容 |
| `GET` | `/api/analyze/formats` | 支援格式 |

## 實作重點

### 格式偵測

JSON、LINE HTML 與 Discord export 各自有不同結構。Parser 先使用內容特徵判斷格式，也允許呼叫端提供 `format_hint`。

### 統一資料模型

各平台輸入先轉成共同 message schema，再計算訊息數、角色數量與基本統計，讓後續分析不用依賴原始格式。

### Import 邊界

`app.models` 使用 lazy export，避免 parser 啟動時載入目前流程不需要的 model。

## 驗證

![Local smoke test](assets/smoke-test.png)

Smoke test 會送入兩則 Discord timestamp sample，並檢查 format、message count、target count、`/health` 與 `/api/analyze/formats`。

## 執行

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

API docs：`http://localhost:8000/docs`

## 限制

- Discord 與 LINE 匯出格式改動時，需要更新偵測規則。
- 目前只有 FastAPI backend。
- 尚未加入完整的資料刪除、去識別化與 consent 流程。

