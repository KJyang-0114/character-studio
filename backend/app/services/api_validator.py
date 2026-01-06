"""
API Key Validator - API 金鑰驗證服務
Requirements: 1.3, 1.5 - API Key 驗證
"""
import httpx
from typing import Tuple

from app.models.config import ModelProvider


class ApiKeyValidator:
    """API 金鑰驗證器"""
    
    async def validate(self, provider: ModelProvider, api_key: str) -> Tuple[bool, str]:
        """
        驗證 API Key
        
        Args:
            provider: AI 供應商
            api_key: API 金鑰
            
        Returns:
            Tuple[bool, str]: (是否有效, 訊息)
        """
        if provider == ModelProvider.OPENAI:
            return await self._validate_openai(api_key)
        elif provider == ModelProvider.CLAUDE:
            return await self._validate_claude(api_key)
        elif provider == ModelProvider.GEMINI:
            return await self._validate_gemini(api_key)
        else:
            return False, f"不支援的供應商: {provider}"
    
    async def _validate_openai(self, api_key: str) -> Tuple[bool, str]:
        """驗證 OpenAI API Key"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    "https://api.openai.com/v1/models",
                    headers={"Authorization": f"Bearer {api_key}"},
                    timeout=10.0
                )
                if response.status_code == 200:
                    return True, "OpenAI API Key 驗證成功"
                elif response.status_code == 401:
                    return False, "OpenAI API Key 無效或已過期"
                else:
                    return False, f"OpenAI API 驗證失敗: {response.status_code}"
        except httpx.TimeoutException:
            return False, "連線逾時，請稍後再試"
        except Exception as e:
            return False, f"驗證過程發生錯誤: {str(e)}"
    
    async def _validate_claude(self, api_key: str) -> Tuple[bool, str]:
        """驗證 Claude (Anthropic) API Key"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.anthropic.com/v1/messages",
                    headers={
                        "x-api-key": api_key,
                        "anthropic-version": "2023-06-01",
                        "content-type": "application/json"
                    },
                    json={
                        "model": "claude-3-haiku-20240307",
                        "max_tokens": 1,
                        "messages": [{"role": "user", "content": "hi"}]
                    },
                    timeout=10.0
                )
                # 200 表示成功，400 可能是參數問題但 key 有效
                if response.status_code in [200, 400]:
                    return True, "Claude API Key 驗證成功"
                elif response.status_code == 401:
                    return False, "Claude API Key 無效或已過期"
                else:
                    return False, f"Claude API 驗證失敗: {response.status_code}"
        except httpx.TimeoutException:
            return False, "連線逾時，請稍後再試"
        except Exception as e:
            return False, f"驗證過程發生錯誤: {str(e)}"
    
    async def _validate_gemini(self, api_key: str) -> Tuple[bool, str]:
        """驗證 Google Gemini API Key"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"https://generativelanguage.googleapis.com/v1/models?key={api_key}",
                    timeout=10.0
                )
                if response.status_code == 200:
                    return True, "Gemini API Key 驗證成功"
                elif response.status_code == 400:
                    return False, "Gemini API Key 無效"
                elif response.status_code == 403:
                    return False, "Gemini API Key 權限不足或已停用"
                else:
                    return False, f"Gemini API 驗證失敗: {response.status_code}"
        except httpx.TimeoutException:
            return False, "連線逾時，請稍後再試"
        except Exception as e:
            return False, f"驗證過程發生錯誤: {str(e)}"


# 全域實例
api_validator = ApiKeyValidator()
