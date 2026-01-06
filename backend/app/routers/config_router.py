"""
Config Router - API 設定端點
Requirements: 1.1, 1.2, 1.3, 1.4, 1.5 - 初始設定、驗證與持久化
"""
from fastapi import APIRouter, HTTPException, status

from app.models.config import (
    ApiConfig,
    ApiConfigResponse,
    ApiKeyValidationRequest,
    ApiKeyValidationResponse,
)
from app.services.config_service import config_service
from app.services.api_validator import api_validator

router = APIRouter()


@router.get("/", response_model=ApiConfigResponse)
async def get_config():
    """
    取得目前設定（不含 API Key）
    
    Returns:
        ApiConfigResponse: 設定資訊（不含敏感資料）
    """
    config = config_service.get_config_response()
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="尚未設定 API 配置"
        )
    return config


@router.post("/", response_model=ApiConfigResponse)
async def save_config(config: ApiConfig):
    """
    儲存 API 設定
    
    Args:
        config: API 設定資料
        
    Returns:
        ApiConfigResponse: 儲存後的設定資訊
    """
    success = config_service.save_config(config)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="儲存設定失敗"
        )
    return ApiConfigResponse(
        provider=config.provider,
        model=config.model,
        is_configured=True
    )


@router.get("/status")
async def get_config_status():
    """
    檢查設定狀態
    
    Returns:
        dict: 設定狀態
    """
    return {
        "is_configured": config_service.is_configured()
    }


@router.delete("/")
async def delete_config():
    """
    刪除設定
    
    Returns:
        dict: 操作結果
    """
    success = config_service.delete_config()
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="刪除設定失敗"
        )
    return {"message": "設定已刪除"}



@router.post("/validate", response_model=ApiKeyValidationResponse)
async def validate_api_key(request: ApiKeyValidationRequest):
    """
    驗證 API Key
    
    Args:
        request: 驗證請求（包含供應商和 API Key）
        
    Returns:
        ApiKeyValidationResponse: 驗證結果
    """
    valid, message = await api_validator.validate(request.provider, request.api_key)
    return ApiKeyValidationResponse(
        valid=valid,
        message=message,
        provider=request.provider
    )
