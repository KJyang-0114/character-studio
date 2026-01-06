"""
Config Models - API 設定資料模型
Requirements: 1.4 - 設定持久化
"""
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class ModelProvider(str, Enum):
    """支援的 AI 模型供應商"""
    GEMINI = "gemini"
    OPENAI = "openai"
    CLAUDE = "claude"


class ApiConfig(BaseModel):
    """API 設定模型"""
    provider: ModelProvider = Field(..., description="AI 模型供應商")
    api_key: str = Field(..., description="API 金鑰", min_length=1)
    model: Optional[str] = Field(None, description="指定模型名稱")
    
    class Config:
        json_schema_extra = {
            "example": {
                "provider": "openai",
                "api_key": "sk-...",
                "model": "gpt-4"
            }
        }


class ApiConfigResponse(BaseModel):
    """API 設定回應（不含敏感資訊）"""
    provider: ModelProvider
    model: Optional[str] = None
    is_configured: bool = True


class ApiKeyValidationRequest(BaseModel):
    """API Key 驗證請求"""
    provider: ModelProvider
    api_key: str = Field(..., min_length=1)


class ApiKeyValidationResponse(BaseModel):
    """API Key 驗證回應"""
    valid: bool
    message: str
    provider: ModelProvider
