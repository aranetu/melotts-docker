from pydantic import BaseModel
from typing import Optional
from enum import Enum

class EnglishAccent(str, Enum):
    """対応している英語アクセント"""
    US = "EN-US"           # アメリカ英語
    BRITISH = "EN-BR"      # イギリス英語
    AUSTRALIAN = "EN-AU"   # オーストラリア英語
    INDIAN = "EN_INDIA"    # インド英語
    DEFAULT = "EN-Default" # デフォルト英語

class SynthesizeRequest(BaseModel):
    """音声合成リクエスト"""
    text: str
    accent: EnglishAccent = EnglishAccent.DEFAULT
    speed: float = 1.0
    
    class Config:
        json_schema_extra = {
            "example": {
                "text": "Hello, this is a sample text for speech synthesis.",
                "accent": "EN-US",
                "speed": 1.0
            }
        }

class SynthesizeResponse(BaseModel):
    """音声合成レスポンス"""
    message: str
    filename: str
    accent_used: str
    
class AccentInfo(BaseModel):
    """アクセント情報"""
    code: str
    name: str
    description: str

class AccentsResponse(BaseModel):
    """利用可能なアクセント一覧"""
    accents: list[AccentInfo]

class HealthResponse(BaseModel):
    """ヘルスチェックレスポンス"""
    status: str
    message: str 