"""
Character Models - 角色資料模型
Requirements: 7.1 - 角色持久化與管理
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field
import uuid


class CharacterInfo(BaseModel):
    """角色基本資訊"""
    name: str = Field(..., description="角色名稱", min_length=1)
    relationship: str = Field(..., description="與用戶的關係類型")
    notes: Optional[str] = Field(None, description="備註說明")


class Character(BaseModel):
    """完整角色模型"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="唯一識別碼")
    name: str = Field(..., description="角色名稱")
    relationship: str = Field(..., description="與用戶的關係類型")
    notes: Optional[str] = Field(None, description="備註說明")
    prompt: str = Field(..., description="生成的提示詞")
    created_at: datetime = Field(default_factory=datetime.now, description="建立時間")
    updated_at: datetime = Field(default_factory=datetime.now, description="更新時間")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "name": "小明",
                "relationship": "朋友",
                "notes": "活潑開朗的性格",
                "prompt": "你是小明...",
                "created_at": "2024-01-01T00:00:00",
                "updated_at": "2024-01-01T00:00:00"
            }
        }


class CharacterCreate(BaseModel):
    """建立角色請求"""
    name: str = Field(..., min_length=1)
    relationship: str = Field(..., min_length=1)
    notes: Optional[str] = None
    prompt: str = Field(..., min_length=1)


class CharacterUpdate(BaseModel):
    """更新角色請求"""
    name: Optional[str] = None
    relationship: Optional[str] = None
    notes: Optional[str] = None
    prompt: Optional[str] = None


class CharacterListResponse(BaseModel):
    """角色列表回應"""
    characters: List[Character]
    total: int
