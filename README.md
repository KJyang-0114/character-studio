# Character Studio

**為想把散亂對話整理成可分析資料的人，這個 FastAPI 原型偵測對話格式、拆出訊息與角色，再回傳結構化 JSON。**

> Backend prototype for normalizing plain text, LINE HTML, Discord exports, and JSON conversations into a consistent schema for later character-analysis experiments.

![Character Studio pipeline](assets/architecture.png)

## 目前做得到的事

- 格式偵測：純文字、LINE HTML、Discord timestamp、JSON。
- 角色分類：以指定 target name 區分 `target` 與 `user`。
- 結構化：輸出 content、timestamp、sender、message count 與 target count。
- API：文字上傳、檔案上傳、支援格式與 health endpoint。

## 核心程式

| 格式偵測 | 結構化 parser |
|---|---|
| ![Format detection](assets/detect-code.png) | ![Parser code](assets/parser-code.png) |

## 技術決策，與我學到的事

1. **上傳不等於可分析。** 不同平台的 timestamp、sender 與換行規則不同，必須先偵測再解析。
2. **Regex 只是 heuristic。** Discord 匯出格式變化會影響偵測，所以 API 保留 `format_hint` 與 validation error。
3. **敏感對話需要資料邊界。** 原型尚未建立完整的刪除、去識別化與 consent 流程，不應上傳真實敏感對話。
4. **Package import 也會影響啟動。** PR98 驗證時將 `app.models` 改為 lazy export，避免 parser 載入所有無關 model。

## 驗證

![Local smoke test](assets/smoke-test.png)

Smoke test 使用兩則 Discord timestamp sample，核對 format、message count、target count、`/health` 與 `/api/analyze/formats`。

## 狀態與限制

- **狀態：FastAPI 後端原型，尚未商業化。**
- Repo 目前沒有 React frontend；舊 README 曾宣稱完整 Web UI、即時對話與一鍵 Discord 部署，已更正。
- AI provider config 與 model schema 已建立，但角色品質、成本與安全還沒有完整 eval。

## 執行

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

API docs：`http://localhost:8000/docs`
