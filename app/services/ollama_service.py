import asyncio
import httpx
from app.models import TranslateRequest, TranslateResponse
from app.utils.token_chunker import TokenChunker
from app.config import OLLAMA_CHAT_URL

def build_translategemma_prompt(text: str, source_lang: str, target_lang: str) -> str:
    # 重要：保留兩個空白行
    return (
        f"You are a professional {source_lang} to {target_lang} translator. "
        f"Your goal is to accurately convey the meaning and nuances of the original {source_lang} text while adhering to "
        f"{target_lang} grammar, vocabulary, and cultural sensitivities.\n"
        f"Produce only the {target_lang} translation, without any additional explanations or commentary. "
        f"Please translate the following {source_lang} text into {target_lang}:\n\n"
        f"{text}"
    )

async def translate_chunk_async(client: httpx.AsyncClient, chunk_text: str, req: TranslateRequest, chunk_index: int) -> tuple[int, str]:
    """異步呼叫 Ollama 翻譯單一區塊，回傳 (索引, 翻譯結果) 以保持順序"""
    prompt = build_translategemma_prompt(
        text=chunk_text,
        source_lang=req.source_lang,
        target_lang=req.target_lang,
    )

    payload = {
        "model": req.model,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "stream": False,
    }

    try:
        response = await client.post(OLLAMA_CHAT_URL, json=payload, timeout=300.0)
        response.raise_for_status()
        data = response.json()
        translated = data.get("message", {}).get("content", "")
        return (chunk_index, translated)
    except Exception as e:
        print(f" Chunk {chunk_index} 翻譯失敗: {e}")
        return (chunk_index, f"[翻譯失敗: {e}]")

async def translate_large_text_async(req: TranslateRequest) -> TranslateResponse:
    chunker = TokenChunker(max_tokens=req.max_tokens, soft_limit_ratio=0.8)
    
    total_tokens = chunker.count_tokens(req.text)
    chunks = chunker.chunk_text(req.text)
    
    if not chunks:
        return TranslateResponse(
            translated_text="",
            original_length=len(req.text),
            chunks_count=0,
            total_tokens_estimated=total_tokens
        )

    print(f"開始併發翻譯 {len(chunks)} 個區塊...")

    # 開啟一個異步 HTTP 客戶端，連線池可以讓我們同時發許多 requsets
    # 注意: 請確保你的 Ollama 伺服器硬體規格可以支撐高併發。Ollama V0.1.33+ 支援 OLLAMA_NUM_PARALLEL
    async with httpx.AsyncClient() as client:
        # 建立所有區塊的非同步任務
        tasks = [
            translate_chunk_async(client, chunk['main_content'], req, i)
            for i, chunk in enumerate(chunks)
        ]
        
        # 使用 asyncio.gather 同時等待所有翻譯完成
        results = await asyncio.gather(*tasks)
        
        # 根據 index 排序 (雖然 gather 保證順序，但明確排序更安全)
        sorted_results = sorted(results, key=lambda x: x[0])
        translated_texts = [res[1] for res in sorted_results]

    final_translation = "\n\n".join(translated_texts)
    
    return TranslateResponse(
        translated_text=final_translation,
        original_length=len(req.text),
        chunks_count=len(chunks),
        total_tokens_estimated=total_tokens
    )
