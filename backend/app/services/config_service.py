"""
Config Service - 設定管理服務
Requirements: 1.4 - 設定持久化
"""
import json
import os
from pathlib import Path
from typing import Optional

from app.models.config import ApiConfig, ApiConfigResponse, ModelProvider


class ConfigService:
    """設定管理服務"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.config_file = self.data_dir / "config.json"
        self._ensure_data_dir()
    
    def _ensure_data_dir(self):
        """確保資料目錄存在"""
        self.data_dir.mkdir(parents=True, exist_ok=True)
    
    def save_config(self, config: ApiConfig) -> bool:
        """儲存設定"""
        try:
            data = {
                "provider": config.provider.value,
                "api_key": config.api_key,
                "model": config.model
            }
            with open(self.config_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception:
            return False
    
    def get_config(self) -> Optional[ApiConfig]:
        """取得設定"""
        if not self.config_file.exists():
            return None
        try:
            with open(self.config_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            return ApiConfig(
                provider=ModelProvider(data["provider"]),
                api_key=data["api_key"],
                model=data.get("model")
            )
        except Exception:
            return None
    
    def get_config_response(self) -> Optional[ApiConfigResponse]:
        """取得設定回應（不含敏感資訊）"""
        config = self.get_config()
        if not config:
            return None
        return ApiConfigResponse(
            provider=config.provider,
            model=config.model,
            is_configured=True
        )
    
    def is_configured(self) -> bool:
        """檢查是否已設定"""
        return self.config_file.exists() and self.get_config() is not None
    
    def delete_config(self) -> bool:
        """刪除設定"""
        try:
            if self.config_file.exists():
                self.config_file.unlink()
            return True
        except Exception:
            return False


# 全域實例
config_service = ConfigService()
