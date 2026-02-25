import sys
import os
import requests
from tqdm import tqdm

# 將專案根目錄加入系統路徑，以載入 app 模組
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.utils.token_chunker import TokenChunker
from app.config import OLLAMA_CHAT_URL, OLLAMA_DEFAULT_MODEL

MODEL = OLLAMA_DEFAULT_MODEL

def build_translategemma_prompt(text: str, source_lang: str, target_lang: str) -> str:
    # 重要：下面在 {TEXT} 前面要保留「兩個空白行」
    return (
        f"You are a professional {source_lang} to {target_lang} translator. "
        f"Your goal is to accurately convey the meaning and nuances of the original {source_lang} text while adhering to "
        f"{target_lang} grammar, vocabulary, and cultural sensitivities.\n"
        f"Produce only the {target_lang} translation, without any additional explanations or commentary. "
        f"Please translate the following {source_lang} text into {target_lang}:\n\n"
        f"{text}"
    )

def translate_chunk(text: str) -> str:
    prompt = build_translategemma_prompt(
        text=text,
        source_lang="繁體中文",
        target_lang="English",
    )

    payload = {
        "model": MODEL,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "stream": False,
    }

    try:
        r = requests.post(OLLAMA_CHAT_URL, json=payload, timeout=300)
        r.raise_for_status()
        data = r.json()
        return data["message"]["content"]  # Ollama chat 回傳結構
    except Exception as e:
        print(f"API 請求失敗: {e}")
        return f"[翻譯失敗: {e}]"

def translate_large_text(text: str, max_tokens: int = 400) -> str:
    """
    支援無限大文本的翻譯函數。
    先將文本進行智慧型切塊，然後逐塊送給 Ollama 翻譯，最後組合。
    """
    # 初始化分塊器
    chunker = TokenChunker(max_tokens=max_tokens, soft_limit_ratio=0.8)
    
    # 計算總 Tokens (用於參考)
    total_tokens = chunker.count_tokens(text)
    print(f"原始文本總字元數: {len(text)} | 估計 Token 數: {total_tokens}")
    
    # 執行文本分塊
    chunks = chunker.chunk_text(text)
    
    if not chunks:
        return ""
        
    print(f"文字被智慧分割為 {len(chunks)} 個區塊，正在開始翻譯...")
    
    translated_texts = []
    
    # 逐塊送進 LLM 翻譯，並顯示進度條
    for chunk in tqdm(chunks, desc="翻譯進度"):
        # chunk 是一個字典，裡面包含 'context_before', 'main_content', 'context_after'
        main_content = chunk['main_content']
        
        # 進行該區塊的翻譯
        translated_chunk = translate_chunk(main_content)
        translated_texts.append(translated_chunk)
        
    # 將所有翻譯好的區塊合併 (根據需求，段落之間用兩個換行符號隔開)
    return "\n\n".join(translated_texts)

if __name__ == "__main__":
    # 這裡建立一個較長的假文章來測試大文本能力
    long_text = "你好，這是一段測試中文。\n今天天氣很好，適合出去玩。\n" * 50
    
    # 我們刻意將 max_tokens 設成 100 來強迫分塊 (實務上可以設定為 500~800)
    final_output = translate_large_text(long_text, max_tokens=100)
    
    print("\n=== 最終大文本翻譯結果 ===")
    print(final_output)
