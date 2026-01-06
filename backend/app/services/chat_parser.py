"""
Chat Parser Service - 對話解析服務
Requirements: 2.3-2.6 - 支援多種對話格式解析
"""
import re
import json
from typing import List, Optional, Tuple
from enum import Enum
from bs4 import BeautifulSoup

from app.models.analysis import ParsedMessage, ParsedConversation


class ChatFormat(str, Enum):
    """支援的對話格式"""
    PLAIN_TEXT = "plain_text"
    LINE_HTML = "line_html"
    DISCORD = "discord"
    JSON = "json"
    UNKNOWN = "unknown"


class ChatParser:
    """對話解析器 - 支援多種格式"""
    
    def __init__(self, target_name: Optional[str] = None):
        """
        初始化解析器
        Args:
            target_name: 目標角色名稱，用於識別角色訊息
        """
        self.target_name = target_name
    
    def detect_format(self, content: str) -> ChatFormat:
        """
        自動偵測對話格式
        Args:
            content: 原始內容
        Returns:
            偵測到的格式
        """
        content_stripped = content.strip()
        
        # 檢查 JSON 格式
        if content_stripped.startswith('[') or content_stripped.startswith('{'):
            try:
                data = json.loads(content_stripped)
                if isinstance(data, list) and len(data) > 0:
                    first_item = data[0]
                    if isinstance(first_item, dict) and ('role' in first_item or 'content' in first_item):
                        return ChatFormat.JSON
            except json.JSONDecodeError:
                pass
        
        # 檢查 LINE HTML 格式
        if '<html' in content.lower() or '<!doctype html' in content.lower():
            if 'line' in content.lower() or 'chathistory' in content.lower():
                return ChatFormat.LINE_HTML
        
        # 檢查 Discord 格式 (通常有特定的時間戳格式)
        discord_patterns = [
            r'\[\d{2}/\d{2}/\d{4} \d{1,2}:\d{2} [AP]M\]',  # [MM/DD/YYYY HH:MM AM/PM]
            r'— \d{2}/\d{2}/\d{4} \d{1,2}:\d{2} [AP]M',    # — MM/DD/YYYY HH:MM AM/PM
        ]
        for pattern in discord_patterns:
            if re.search(pattern, content):
                return ChatFormat.DISCORD
        
        # 預設為純文字格式
        return ChatFormat.PLAIN_TEXT
    
    def parse(self, content: str, format_hint: Optional[ChatFormat] = None) -> ParsedConversation:
        """
        解析對話內容
        Args:
            content: 原始內容
            format_hint: 格式提示，若為 None 則自動偵測
        Returns:
            解析後的對話
        """
        detected_format = format_hint or self.detect_format(content)
        
        if detected_format == ChatFormat.PLAIN_TEXT:
            messages = self.parse_plain_text(content)
        elif detected_format == ChatFormat.LINE_HTML:
            messages = self.parse_line_html(content)
        elif detected_format == ChatFormat.DISCORD:
            messages = self.parse_discord(content)
        elif detected_format == ChatFormat.JSON:
            messages = self.parse_json(content)
        else:
            messages = []
        
        # 計算統計
        target_count = sum(1 for m in messages if m.role == "target")
        
        return ParsedConversation(
            messages=messages,
            format_detected=detected_format.value,
            total_messages=len(messages),
            target_messages=target_count
        )

    def parse_plain_text(self, content: str) -> List[ParsedMessage]:
        """
        解析純文字格式對話
        Requirements: 2.3 - 支援純文字格式
        
        支援的格式:
        1. "名稱: 訊息內容"
        2. "名稱：訊息內容" (全形冒號)
        3. "[時間] 名稱: 訊息內容"
        4. "名稱 (時間): 訊息內容"
        
        Args:
            content: 純文字內容
        Returns:
            解析後的訊息列表
        """
        messages: List[ParsedMessage] = []
        lines = content.strip().split('\n')
        
        # 常見的對話格式正則表達式
        patterns = [
            # [時間] 名稱: 訊息
            r'^\[([^\]]+)\]\s*([^:：]+)[：:]\s*(.+)$',
            # 名稱 (時間): 訊息
            r'^([^(（]+)\s*[（(]([^)）]+)[)）][：:]\s*(.+)$',
            # 名稱: 訊息 或 名稱：訊息
            r'^([^:：]+)[：:]\s*(.+)$',
        ]
        
        current_sender = None
        current_content_lines: List[str] = []
        current_timestamp = None
        
        def flush_message():
            """將累積的訊息加入列表"""
            nonlocal current_sender, current_content_lines, current_timestamp
            if current_sender and current_content_lines:
                content_text = '\n'.join(current_content_lines).strip()
                if content_text:
                    role = self._determine_role(current_sender)
                    messages.append(ParsedMessage(
                        role=role,
                        content=content_text,
                        timestamp=current_timestamp,
                        sender_name=current_sender.strip()
                    ))
            current_sender = None
            current_content_lines = []
            current_timestamp = None
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            matched = False
            
            # 嘗試匹配各種格式
            for i, pattern in enumerate(patterns):
                match = re.match(pattern, line)
                if match:
                    flush_message()
                    groups = match.groups()
                    
                    if i == 0:  # [時間] 名稱: 訊息
                        current_timestamp = groups[0]
                        current_sender = groups[1]
                        current_content_lines = [groups[2]]
                    elif i == 1:  # 名稱 (時間): 訊息
                        current_sender = groups[0]
                        current_timestamp = groups[1]
                        current_content_lines = [groups[2]]
                    else:  # 名稱: 訊息
                        current_sender = groups[0]
                        current_content_lines = [groups[1]]
                    
                    matched = True
                    break
            
            # 如果沒有匹配到新訊息格式，視為前一訊息的延續
            if not matched and current_sender:
                current_content_lines.append(line)
        
        # 處理最後一則訊息
        flush_message()
        
        return messages
    
    def _determine_role(self, sender_name: str) -> str:
        """
        判斷發送者角色
        Args:
            sender_name: 發送者名稱
        Returns:
            角色類型 (target/user/unknown)
        """
        if not sender_name:
            return "unknown"
        
        sender_lower = sender_name.lower().strip()
        
        # 如果有設定目標名稱，進行比對
        if self.target_name:
            target_lower = self.target_name.lower().strip()
            if sender_lower == target_lower or target_lower in sender_lower:
                return "target"
        
        # 常見的用戶標識
        user_indicators = ['me', 'user', '我', 'myself', 'you']
        if sender_lower in user_indicators:
            return "user"
        
        # 預設為 user（假設對話中非目標角色的都是用戶）
        return "user"

    def parse_line_html(self, content: str) -> List[ParsedMessage]:
        """
        解析 LINE 匯出的 HTML 格式
        Requirements: 2.4 - 支援 LINE chat export format (HTML)
        
        LINE 匯出的 HTML 結構通常包含:
        - .message 類別的 div 包含每則訊息
        - .name 類別包含發送者名稱
        - .text 類別包含訊息內容
        - .date 類別包含時間戳記
        
        Args:
            content: HTML 內容
        Returns:
            解析後的訊息列表
        """
        messages: List[ParsedMessage] = []
        
        try:
            soup = BeautifulSoup(content, 'html.parser')
            
            # LINE 匯出格式的常見結構
            # 嘗試多種可能的 CSS 選擇器
            message_selectors = [
                '.message',
                '.chatlog .msg',
                '[class*="message"]',
                '.MdNonWordsStyle',  # LINE 特有的類別
            ]
            
            message_elements = []
            for selector in message_selectors:
                elements = soup.select(selector)
                if elements:
                    message_elements = elements
                    break
            
            # 如果找不到特定結構，嘗試解析整個文字內容
            if not message_elements:
                # 嘗試從純文字中提取
                text_content = soup.get_text(separator='\n')
                return self.parse_plain_text(text_content)
            
            for msg_elem in message_elements:
                # 嘗試提取發送者名稱
                name_elem = msg_elem.select_one('.name, .sender, [class*="name"]')
                sender_name = name_elem.get_text(strip=True) if name_elem else None
                
                # 嘗試提取訊息內容
                content_elem = msg_elem.select_one('.text, .content, [class*="text"]')
                if content_elem:
                    msg_content = content_elem.get_text(strip=True)
                else:
                    # 如果沒有特定的內容元素，取整個訊息的文字
                    msg_content = msg_elem.get_text(strip=True)
                    # 移除發送者名稱
                    if sender_name and msg_content.startswith(sender_name):
                        msg_content = msg_content[len(sender_name):].strip()
                
                # 嘗試提取時間戳記
                time_elem = msg_elem.select_one('.date, .time, .timestamp, [class*="time"]')
                timestamp = time_elem.get_text(strip=True) if time_elem else None
                
                if msg_content:
                    role = self._determine_role(sender_name) if sender_name else "unknown"
                    messages.append(ParsedMessage(
                        role=role,
                        content=msg_content,
                        timestamp=timestamp,
                        sender_name=sender_name
                    ))
            
        except Exception as e:
            # 如果 HTML 解析失敗，嘗試純文字解析
            text_content = re.sub(r'<[^>]+>', '', content)
            return self.parse_plain_text(text_content)
        
        return messages

    def parse_discord(self, content: str) -> List[ParsedMessage]:
        """
        解析 Discord 匯出格式
        Requirements: 2.5 - 支援 Discord chat export format
        
        Discord 匯出格式通常為:
        1. DiscordChatExporter 格式:
           [MM/DD/YYYY HH:MM AM/PM] Username
           Message content
        
        2. 簡單格式:
           Username — MM/DD/YYYY HH:MM AM/PM
           Message content
        
        3. JSON 格式 (由 DiscordChatExporter 產生)
        
        Args:
            content: Discord 匯出內容
        Returns:
            解析後的訊息列表
        """
        messages: List[ParsedMessage] = []
        
        # 嘗試 JSON 格式
        try:
            data = json.loads(content)
            if isinstance(data, dict) and 'messages' in data:
                for msg in data['messages']:
                    author = msg.get('author', {})
                    sender_name = author.get('name') or author.get('nickname', 'Unknown')
                    msg_content = msg.get('content', '')
                    timestamp = msg.get('timestamp', '')
                    
                    if msg_content:
                        role = self._determine_role(sender_name)
                        messages.append(ParsedMessage(
                            role=role,
                            content=msg_content,
                            timestamp=timestamp,
                            sender_name=sender_name
                        ))
                return messages
        except (json.JSONDecodeError, TypeError):
            pass
        
        # 文字格式解析
        lines = content.strip().split('\n')
        
        # Discord 格式正則表達式
        patterns = [
            # [MM/DD/YYYY HH:MM AM/PM] Username
            r'^\[(\d{2}/\d{2}/\d{4} \d{1,2}:\d{2} [AP]M)\]\s*(.+)$',
            # Username — MM/DD/YYYY HH:MM AM/PM
            r'^(.+?)\s*—\s*(\d{2}/\d{2}/\d{4} \d{1,2}:\d{2} [AP]M)$',
            # Username#1234 — Today at HH:MM AM/PM
            r'^(.+?#\d{4})\s*—\s*(.+)$',
            # Username — Today at HH:MM
            r'^(.+?)\s*—\s*(Today at .+|Yesterday at .+)$',
        ]
        
        current_sender = None
        current_timestamp = None
        current_content_lines: List[str] = []
        
        def flush_message():
            nonlocal current_sender, current_timestamp, current_content_lines
            if current_sender and current_content_lines:
                content_text = '\n'.join(current_content_lines).strip()
                if content_text:
                    role = self._determine_role(current_sender)
                    messages.append(ParsedMessage(
                        role=role,
                        content=content_text,
                        timestamp=current_timestamp,
                        sender_name=current_sender.strip()
                    ))
            current_sender = None
            current_timestamp = None
            current_content_lines = []
        
        for line in lines:
            line_stripped = line.strip()
            if not line_stripped:
                continue
            
            matched = False
            
            for i, pattern in enumerate(patterns):
                match = re.match(pattern, line_stripped)
                if match:
                    flush_message()
                    groups = match.groups()
                    
                    if i == 0:  # [timestamp] username
                        current_timestamp = groups[0]
                        current_sender = groups[1]
                    else:  # username — timestamp
                        current_sender = groups[0]
                        current_timestamp = groups[1]
                    
                    matched = True
                    break
            
            if not matched:
                if current_sender:
                    current_content_lines.append(line_stripped)
                else:
                    # 可能是純訊息內容，嘗試作為獨立訊息
                    pass
        
        flush_message()
        
        # 如果沒有解析到任何訊息，回退到純文字解析
        if not messages:
            return self.parse_plain_text(content)
        
        return messages

    def parse_json(self, content: str) -> List[ParsedMessage]:
        """
        解析 JSON 格式對話
        Requirements: 2.6 - 支援 JSON format with role/content structure
        
        支援的 JSON 結構:
        1. OpenAI 格式: [{"role": "user", "content": "..."}]
        2. 自定義格式: [{"sender": "...", "message": "..."}]
        3. 帶時間戳: [{"role": "...", "content": "...", "timestamp": "..."}]
        
        Args:
            content: JSON 內容
        Returns:
            解析後的訊息列表
        """
        messages: List[ParsedMessage] = []
        
        try:
            data = json.loads(content.strip())
            
            # 處理陣列格式
            if isinstance(data, list):
                items = data
            # 處理物件格式 (可能有 messages 欄位)
            elif isinstance(data, dict):
                items = data.get('messages', data.get('conversation', [data]))
            else:
                return []
            
            for item in items:
                if not isinstance(item, dict):
                    continue
                
                # 嘗試提取角色
                role = item.get('role') or item.get('sender') or item.get('from', 'unknown')
                
                # 嘗試提取內容
                msg_content = item.get('content') or item.get('message') or item.get('text', '')
                
                # 嘗試提取時間戳
                timestamp = item.get('timestamp') or item.get('time') or item.get('date')
                
                # 嘗試提取發送者名稱
                sender_name = item.get('name') or item.get('sender_name') or item.get('author')
                if isinstance(sender_name, dict):
                    sender_name = sender_name.get('name', '')
                
                if msg_content:
                    # 標準化角色名稱
                    normalized_role = self._normalize_json_role(role, sender_name)
                    
                    messages.append(ParsedMessage(
                        role=normalized_role,
                        content=str(msg_content),
                        timestamp=str(timestamp) if timestamp else None,
                        sender_name=str(sender_name) if sender_name else None
                    ))
        
        except json.JSONDecodeError:
            return []
        
        return messages
    
    def _normalize_json_role(self, role: str, sender_name: Optional[str] = None) -> str:
        """
        標準化 JSON 中的角色名稱
        Args:
            role: 原始角色名稱
            sender_name: 發送者名稱
        Returns:
            標準化的角色 (target/user/assistant/system)
        """
        role_lower = str(role).lower().strip()
        
        # OpenAI 格式的角色
        if role_lower in ['assistant', 'ai', 'bot', 'gpt']:
            # 如果有目標名稱，檢查是否匹配
            if self.target_name:
                return "target"
            return "assistant"
        
        if role_lower in ['user', 'human', 'me']:
            return "user"
        
        if role_lower == 'system':
            return "system"
        
        # 如果角色名稱與目標名稱匹配
        if self.target_name and role_lower == self.target_name.lower():
            return "target"
        
        # 使用發送者名稱判斷
        if sender_name:
            return self._determine_role(sender_name)
        
        return "unknown"


# 建立單例實例
chat_parser = ChatParser()


def create_parser(target_name: Optional[str] = None) -> ChatParser:
    """
    建立新的解析器實例
    Args:
        target_name: 目標角色名稱
    Returns:
        ChatParser 實例
    """
    return ChatParser(target_name=target_name)
