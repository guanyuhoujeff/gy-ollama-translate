# gy-ollama-translate

[English](README.md) | **繁體中文**

利用 FastAPI 與 Ollama 提供的一個無限制長度、高效且支援異步處理的文本翻譯服務。

本專案主要解決大型語言模型 (LLM) 對於輸入文本長度 (上下文視窗) 的限制。透過內建的 `TokenChunker` 來智慧型且優雅地依照段落及句點進行文章分塊，隨後可透過並發 (Concurrency) 呼叫 Ollama 模型，大幅提昇了超長文本的翻譯效率。

## 專案結構

```text
gy-ollama-translate/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI 核心服務與 API 路由
│   ├── config.py                  # 環境變數設定檔讀取
│   ├── models.py                  # Pydantic 資料模型與結構 (Schema)
│   ├── services/
│   │   ├── __init__.py
│   │   └── ollama_service.py      # 與 Ollama API 溝通的異步邏輯
│   └── utils/
│       ├── __init__.py
│       └── token_chunker.py       # 智慧型文章切塊工具
├── scripts/
│   └── ollama_translate.py        # 終端機命令列版本的翻譯腳本 (供測試/除錯用)
├── tests/
│   ├── __init__.py
│   └── test_token_chunker.py      # 針對 TokenChunker 的測試與範例腳本
├── .env.example                   # 環境變數範例檔
├── Dockerfile                     # Dockerfile
├── docker-compose.yml             # docker-compose.yml
├── requirements.txt               # 專案相依套件清單
├── README.md                      # 英文說明文件
└── zh_README.md                   # 中文說明文件
```

## 功能特色
- **智慧型分塊 (`TokenChunker`)**: 基於 `tiktoken` 實現軟硬限制 (Soft/Hard constraints)，在保持語義完整的同時，將過長文章依照段落、句子精確斷開。
- **異步平行翻譯**: 在 FastAPI 內採用 `httpx.AsyncClient` 與 `asyncio.gather`，將多個區塊同時間發送給 Ollama，成倍提昇超長文章的翻譯速度（註：需確保伺服器硬體資源足以應付高併發）。
- **內建 CLI 測試**: 提供單獨的 Python 指令碼 `scripts/ollama_translate.py` 可進行終端機內的同步進度條測試。
- **高擴充性**: FastAPI 的現代化專案架構，輕易抽換 Model Schema 或接上資料庫等其它服務。

## 如何開始

### 1. 環境建置與安裝套件
本專案推薦使用 [uv](https://github.com/astral-sh/uv) 來進行套件與環境管理，它的速度極快且非常方便。

請確保您的環境已安裝 `uv`（以及 Python 3.9+），然後執行以下指令建立虛擬環境並安裝相依套件：

```bash
# 建立虛擬環境
uv venv

# Windows 啟用虛擬環境
.venv\Scripts\activate

# Linux/Mac 啟用虛擬環境
source .venv/bin/activate

# 安裝相依套件
uv pip install -r requirements.txt
```

### 2. 環境設定與 Ollama 連線
- 確保您有一個可用的 Ollama 伺服器，並載入翻譯所需的模型（專案預設為 `translategemma:12b`）。

若您尚無 Ollama 環境，可以使用 Docker 快速建立並下載模型：
```bash
# 啟動 Ollama 容器 (支援 GPU)
docker run -d --gpus=all -v ollama:/root/.ollama -p 11434:11434 -e OLLAMA_KEEP_ALIVE=-1 --name ollama ollama/ollama

# 進入容器並下載預設的翻譯模型
docker exec -it ollama ollama pull translategemma:12b
```

### 3. 環境變數設定 (.env)
本專案的相關設定參數已抽離至環境變數中處理，您可以複製一份 `.env.example` 為 `.env` 來進行客製化設定：
```bash
cp .env.example .env
```
在 `.env` 中，您可以修改以下參數，以符合您的網路配置：
```ini
OLLAMA_CHAT_URL=http://localhost:11434/api/chat
OLLAMA_DEFAULT_MODEL=translategemma:12b
API_HOST=0.0.0.0
API_PORT=8000
```

### 4. 啟動 FastAPI 服務

使用 `uv run` 來啟動伺服器：

```bash
uv run python app/main.py
# 或使用原本的 uvicorn 指令：
# uv run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
啟動後會看到服務在設定的 IP 與 Port (如 `http://0.0.0.0:8000`) 運行。您可以進入 `http://127.0.0.1:8000/docs` 使用自動生成的 Swagger UI 進行 API 測試。

### 5. API 使用方式 (POST `/translate`)

傳送 JSON 請求來翻譯大文本：
```json
{
  "text": "這是很長很長的一篇文章...",
  "source_lang": "繁體中文",
  "target_lang": "English",
  "model": "translategemma:12b",
  "max_tokens": 800
}
```

伺服器將利用 TokenChunker 進行拆塊處理並發送翻譯請求，完成後將回傳已組合好的最終翻譯字串與統計資料。

若使用 Python `requests` 套件來呼叫此 API，範例程式碼如下：
```python
import requests

url = "http://127.0.0.1:8000/translate"
payload = {
    "text": "這是很長很長的一篇文章...\n今天天氣很好，適合出去玩。",
    "source_lang": "繁體中文",
    "target_lang": "English",
    "model": "translategemma:12b",
    "max_tokens": 800
}

response = requests.post(url, json=payload)

if response.status_code == 200:
    data = response.json()
    print("翻譯結果：")
    print(data["translated_text"])
    print(f"\n統計：共 {data['chunks_count']} 個區塊, {data['total_tokens_estimated']} tokens")
else:
    print(f"請求失敗: {response.status_code}, {response.text}")
```

### 6. 命令列 (CLI) 測試
若不想啟動 FastAPI，想直接透過終端機觀看翻譯流程進度，可執行：
```bash
uv run python scripts/ollama_translate.py
```
這將採用串列 (Synchronous) 的方式向 Ollama 請求翻譯，並帶有 tqdm 進度條顯示。

### 7. 執行測試
```bash
uv run pytest tests/
# 或者直接執行腳本觀察分塊結果：
uv run python tests/test_token_chunker.py
```

## Docker 部署

本專案已提供 `Dockerfile` 與 `docker-compose.yml`，可以快速將服務容器化部署。

### 使用 Docker 建置與執行
```bash
# 建置映像
docker build -t gy-ollama-translate .

# 執行容器（讀取 .env 內的設定）
docker run -d -p 8000:8000 --env-file .env --name gy-translate gy-ollama-translate
```

### 使用 Docker Compose（推薦）
```bash
# 啟動（自動 build + run）
docker compose up -d

# 停止
docker compose down
```

## 開源授權暨致謝 (License & Acknowledgement)

本專案的核心演算法（如 `TokenChunker` 智慧型分塊邏輯）主要參考並使用了 **[hydropix/TranslateBooksWithLLMs](https://github.com/hydropix/TranslateBooksWithLLMs)** 專案。

非常感謝原作者 `hydropix` 的開源貢獻，也請各位在使用本專案時務必尊重原作者的授權規範。

因為該專案採用的是 **GNU Affero General Public License v3.0 (AGPL-3.0)**，基於開源的 Copyleft 傳染條款，本專案 `gy-ollama-translate` 也必須開源，並同樣採用 **AGPL-3.0** 授權條款進行釋出。詳細條文請參閱目錄下的 `LICENSE` 檔案。

如果您要將本專案用於商業用途或作為網路服務（Network Service）對外開放給其他人使用，請務必了解 AGPL-3.0 的核心規範：**您必須向透過網路存取該服務的使用者，開放您包含修改後的完整伺服器端原始碼**。
