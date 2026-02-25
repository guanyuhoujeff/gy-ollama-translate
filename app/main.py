from fastapi import FastAPI, HTTPException
from app.models import TranslateRequest, TranslateResponse
from app.services.ollama_service import translate_large_text_async

app = FastAPI(
    title="Ollama Async Translation API",
    description="利用 TokenChunker 與 Ollama 提供無限長度且支援異步平行處理的翻譯服務",
    version="1.0.0"
)

@app.post("/translate", response_model=TranslateResponse)
async def api_translate(req: TranslateRequest):
    """
    接受長文本，利用 TokenChunker 拆塊後，並行非同步地傳給 Ollama 進行翻譯，最後組合回傳。
    """
    try:
        return await translate_large_text_async(req)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
async def health_check():
    """確認服務是否存活"""
    return {"status": "ok", "message": "Ollama Async Translator API is running."}

if __name__ == "__main__":
    import uvicorn
    from app.config import API_HOST, API_PORT
    print(f"啟動伺服器：http://{API_HOST}:{API_PORT}")
    uvicorn.run("app.main:app", host=API_HOST, port=API_PORT, reload=True)
