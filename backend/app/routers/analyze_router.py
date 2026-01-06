"""
Analyze Router - 對話分析 API
Requirements: 2.1, 2.7, 2.8 - 對話上傳與解析
"""
from typing import Optional
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from pydantic import BaseModel

from app.models.analysis import ParsedConversation, ParsedMessage
from app.services.chat_parser import create_parser, ChatFormat


router = APIRouter()


class UploadResponse(BaseModel):
    """上傳回應"""
    success: bool
    conversation: Optional[ParsedConversation] = None
    error: Optional[str] = None
    supported_formats: list[str] = [
        "plain_text",
        "line_html", 
        "discord",
        "json"
    ]


class TextUploadRequest(BaseModel):
    """文字上傳請求"""
    content: str
    target_name: Optional[str] = None
    format_hint: Optional[str] = None


SUPPORTED_EXTENSIONS = {'.txt', '.html', '.htm', '.json', '.md'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB


@router.post("/upload", response_model=UploadResponse)
async def upload_chat_file(
    file: UploadFile = File(...),
    target_name: Optional[str] = Form(None),
    format_hint: Optional[str] = Form(None)
):
    """
    上傳對話檔案並解析
    Requirements: 2.1 - 支援拖拽上傳
    Requirements: 2.7 - 顯示解析後的訊息預覽
    Requirements: 2.8 - 不支援的格式顯示錯誤
    
    Args:
        file: 上傳的檔案
        target_name: 目標角色名稱
        format_hint: 格式提示 (plain_text, line_html, discord, json)
    
    Returns:
        解析結果
    """
    # 檢查檔案大小
    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Maximum size is {MAX_FILE_SIZE // (1024*1024)}MB"
        )
    
    # 檢查檔案類型
    filename = file.filename or ""
    file_ext = ""
    if "." in filename:
        file_ext = "." + filename.rsplit(".", 1)[-1].lower()
    
    if file_ext and file_ext not in SUPPORTED_EXTENSIONS:
        return UploadResponse(
            success=False,
            error=f"Unsupported file format: {file_ext}. Supported formats: {', '.join(SUPPORTED_EXTENSIONS)}"
        )
    
    # 解碼內容
    try:
        text_content = content.decode('utf-8')
    except UnicodeDecodeError:
        try:
            text_content = content.decode('utf-8-sig')
        except UnicodeDecodeError:
            try:
                text_content = content.decode('gbk')
            except UnicodeDecodeError:
                return UploadResponse(
                    success=False,
                    error="Unable to decode file. Please ensure the file is UTF-8 encoded."
                )
    
    # 建立解析器並解析
    parser = create_parser(target_name=target_name)
    
    # 處理格式提示
    hint = None
    if format_hint:
        try:
            hint = ChatFormat(format_hint)
        except ValueError:
            pass
    
    try:
        conversation = parser.parse(text_content, format_hint=hint)
        
        if not conversation.messages:
            return UploadResponse(
                success=False,
                error="No messages found in the file. Please check the file format."
            )
        
        return UploadResponse(
            success=True,
            conversation=conversation
        )
    
    except Exception as e:
        return UploadResponse(
            success=False,
            error=f"Failed to parse file: {str(e)}"
        )


@router.post("/upload/text", response_model=UploadResponse)
async def upload_chat_text(request: TextUploadRequest):
    """
    上傳對話文字並解析
    Requirements: 2.2 - 支援複製貼上文字輸入
    Requirements: 2.7 - 顯示解析後的訊息預覽
    
    Args:
        request: 文字上傳請求
    
    Returns:
        解析結果
    """
    if not request.content or not request.content.strip():
        return UploadResponse(
            success=False,
            error="Content cannot be empty"
        )
    
    # 建立解析器並解析
    parser = create_parser(target_name=request.target_name)
    
    # 處理格式提示
    hint = None
    if request.format_hint:
        try:
            hint = ChatFormat(request.format_hint)
        except ValueError:
            pass
    
    try:
        conversation = parser.parse(request.content, format_hint=hint)
        
        if not conversation.messages:
            return UploadResponse(
                success=False,
                error="No messages found in the content. Please check the format."
            )
        
        return UploadResponse(
            success=True,
            conversation=conversation
        )
    
    except Exception as e:
        return UploadResponse(
            success=False,
            error=f"Failed to parse content: {str(e)}"
        )


@router.get("/formats")
async def get_supported_formats():
    """
    取得支援的對話格式
    
    Returns:
        支援的格式列表及說明
    """
    return {
        "formats": [
            {
                "id": "plain_text",
                "name": "Plain Text",
                "description": "純文字格式，支援 '名稱: 訊息' 格式",
                "extensions": [".txt", ".md"]
            },
            {
                "id": "line_html",
                "name": "LINE HTML",
                "description": "LINE 匯出的 HTML 對話紀錄",
                "extensions": [".html", ".htm"]
            },
            {
                "id": "discord",
                "name": "Discord",
                "description": "Discord 匯出的對話紀錄 (文字或 JSON)",
                "extensions": [".txt", ".json"]
            },
            {
                "id": "json",
                "name": "JSON",
                "description": "JSON 格式，支援 OpenAI 格式 [{role, content}]",
                "extensions": [".json"]
            }
        ]
    }
