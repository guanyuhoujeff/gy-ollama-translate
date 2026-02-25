from pydantic import BaseModel, Field

DEFAULT_MODEL = "translategemma:12b"

class TranslateRequest(BaseModel):
    text: str = Field(..., description="要翻譯的原始文章")
    source_lang: str = Field(default="繁體中文", description="來源語言")
    target_lang: str = Field(default="English", description="目標語言")
    model: str = Field(default=DEFAULT_MODEL, description="Ollama 模型名稱")
    max_tokens: int = Field(default=800, description="切割每個文字區塊的 Max Tokens 限度")

class TranslateResponse(BaseModel):
    translated_text: str
    original_length: int
    chunks_count: int
    total_tokens_estimated: int
