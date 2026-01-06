# Character Studio 角色克隆工作室

一個 Web 應用程式，讓你可以透過上傳對話紀錄，自動生成角色扮演機器人的提示詞。

## 功能特色

- 📤 **多格式對話上傳** - 支援純文字、LINE HTML、Discord、JSON 格式
- 🔍 **智能分析** - 自動分析語言風格、性格特徵
- ✨ **提示詞生成** - 根據分析結果生成角色提示詞
- 💬 **即時測試** - 與生成的角色即時對話測試
- 🔧 **調整助手** - 透過自然語言調整提示詞
- 🤖 **Discord 部署** - 一鍵部署到 Discord

## 技術架構

- **Frontend**: React + TailwindCSS + Vite
- **Backend**: FastAPI + Python
- **AI**: 支援 Gemini / OpenAI / Claude

## 快速開始

### 使用 Docker Compose

```bash
docker compose up -d
```

### 手動啟動

**Backend:**
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## API 端點

- `POST /api/analyze/upload` - 上傳對話檔案
- `POST /api/analyze/upload/text` - 上傳對話文字
- `GET /api/analyze/formats` - 取得支援格式
- `POST /api/config` - 儲存設定
- `GET /api/config` - 取得設定

## 授權

MIT License
