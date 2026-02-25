import os
from dotenv import load_dotenv

# 載入 .env 檔案內定義的環境變數
load_dotenv()

# Ollama 伺服器設定
OLLAMA_CHAT_URL = os.getenv("OLLAMA_CHAT_URL", "http://192.168.1.37:11434/api/chat")
OLLAMA_DEFAULT_MODEL = os.getenv("OLLAMA_DEFAULT_MODEL", "translategemma:12b")

# FastAPI 伺服器設定
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", 8000))
