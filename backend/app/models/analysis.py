"""
Analysis Models - 對話分析資料模型
Requirements: 4.1-4.5 - 對話分析與提示詞生成
"""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class LanguageFingerprint(BaseModel):
    """語言指紋分析結果"""
    avg_sentence_length: float = Field(..., description="平均句子長度")
    common_particles: List[str] = Field(default_factory=list, description="常用語氣詞")
    common_phrases: List[str] = Field(default_factory=list, description="常用詞組")
    punctuation_style: str = Field("", description="標點符號風格")
    emoji_usage: List[str] = Field(default_factory=list, description="常用表情符號")


class PersonalityTrait(BaseModel):
    """性格特徵"""
    trait: str = Field(..., description="特徵名稱")
    description: str = Field(..., description="特徵描述")
    confidence: float = Field(..., ge=0, le=1, description="信心度 0-1")


class DialogueExample(BaseModel):
    """對話範例"""
    scenario: str = Field(..., description="情境描述")
    user_message: str = Field(..., description="用戶訊息")
    character_response: str = Field(..., description="角色回應")
    is_positive: bool = Field(True, description="是否為正面範例")


class AnalysisResult(BaseModel):
    """完整分析結果"""
    fingerprint: LanguageFingerprint = Field(..., description="語言指紋")
    traits: List[PersonalityTrait] = Field(default_factory=list, description="性格特徵")
    examples: List[DialogueExample] = Field(default_factory=list, description="對話範例")
    forbidden_words: List[str] = Field(default_factory=list, description="禁用詞彙")
    raw_stats: Dict[str, Any] = Field(default_factory=dict, description="原始統計數據")


class ParsedMessage(BaseModel):
    """解析後的訊息"""
    role: str = Field(..., description="發送者角色 (user/assistant/target)")
    content: str = Field(..., description="訊息內容")
    timestamp: Optional[str] = Field(None, description="時間戳記")
    sender_name: Optional[str] = Field(None, description="發送者名稱")


class ParsedConversation(BaseModel):
    """解析後的對話"""
    messages: List[ParsedMessage] = Field(default_factory=list)
    format_detected: str = Field("unknown", description="偵測到的格式")
    total_messages: int = Field(0, description="總訊息數")
    target_messages: int = Field(0, description="目標角色訊息數")


class GeneratedPrompt(BaseModel):
    """生成的提示詞"""
    prompt: str = Field(..., description="完整提示詞")
    sections: Dict[str, str] = Field(default_factory=dict, description="各區段內容")
    analysis_summary: str = Field("", description="分析摘要")
