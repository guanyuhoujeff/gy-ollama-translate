import sys
import os

# 將專案根目錄加入系統路徑，以載入 app 模組
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.utils.token_chunker import TokenChunker

def test_standalone_chunker():
    sample_text = """這是一段測試文本，用來觀察獨立版 TokenChunker 的行為。
我們將設定一個非常小的 max_tokens 值，強迫系統進行多次分斷。

在人工智慧的發展過程中，大型語言模型扮演了無比重要的角色。
但是，它們的輸入長度是有極限的。因此，將長長的文本切割成適合的大小就顯得尤為關鍵。

好的分塊機制不能隨便在某個字中間切斷。如果一句話「今天天氣真好」被硬生生切成「今天天」和「氣真好」送去翻譯，翻譯出來的意思可能就完全走樣了。
這就是為什麼 TokenChunker 會使用軟限制 (soft limit) 和硬限制 (hard limit)。

這句話故意弄得很長很長很長以便於測試句子切割邏輯。"""

    print(f"原始文本字元數: {len(sample_text)}\n")
    
    chunker = TokenChunker(max_tokens=80, soft_limit_ratio=0.8)
    
    total_tokens = chunker.count_tokens(sample_text)
    print(f"總 Token 數: {total_tokens}\n")

    print("-" * 50)
    print("開始進行分塊...\n")
    
    chunks = chunker.chunk_text(sample_text)

    for i, chunk in enumerate(chunks, 1):
        print(f"=== Chunk {i} ===")
        if chunk.get('context_before'):
            print(f"[Context Before] {chunk['context_before']}")
            
        print(f"[Main Content   ] {chunk['main_content']}")
        
        if chunk.get('context_after'):
            print(f"[Context After ] {chunk['context_after']}")
            
        tokens = chunker.count_tokens(chunk['main_content'])
        print(f"(區塊 Tokens: {tokens}, 字元數: {len(chunk['main_content'])})")
        print("="*20 + "\n")

    stats = chunker.get_stats(chunks)
    print("--- 統計結果 ---")
    print(f"總區塊數: {stats['total_chunks']}")
    print(f"最大一塊 Token 數: {stats['max_tokens']}")

if __name__ == "__main__":
    test_standalone_chunker()
