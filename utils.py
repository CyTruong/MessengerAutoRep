"""
Utility functions for Facebook Messenger operations
"""

import json
import logging
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


def create_text_message(text: str) -> Dict:
    """
    Tạo message object cho tin nhắn văn bản
    
    Args:
        text: Nội dung tin nhắn
        
    Returns:
        Dict: Message object
    """
    return {
        'text': text
    }


def create_quick_reply_message(text: str, quick_replies: List[Dict]) -> Dict:
    """
    Tạo message object với quick replies
    
    Args:
        text: Nội dung tin nhắn
        quick_replies: Danh sách quick reply buttons
        
    Returns:
        Dict: Message object với quick replies
    """
    return {
        'text': text,
        'quick_replies': quick_replies
    }


def create_quick_reply_button(title: str, payload: str, image_url: Optional[str] = None) -> Dict:
    """
    Tạo quick reply button
    
    Args:
        title: Text hiển thị trên button
        payload: Data được gửi khi user click
        image_url: URL hình ảnh (optional)
        
    Returns:
        Dict: Quick reply button object
    """
    button = {
        'content_type': 'text',
        'title': title,
        'payload': payload
    }
    
    if image_url:
        button['image_url'] = image_url
        
    return button


def create_generic_template(elements: List[Dict]) -> Dict:
    """
    Tạo generic template message
    
    Args:
        elements: Danh sách các element trong template
        
    Returns:
        Dict: Generic template message object
    """
    return {
        'attachment': {
            'type': 'template',
            'payload': {
                'template_type': 'generic',
                'elements': elements
            }
        }
    }


def create_template_element(title: str, subtitle: str, image_url: str, buttons: List[Dict]) -> Dict:
    """
    Tạo element cho generic template
    
    Args:
        title: Tiêu đề
        subtitle: Phụ đề
        image_url: URL hình ảnh
        buttons: Danh sách buttons
        
    Returns:
        Dict: Template element object
    """
    return {
        'title': title,
        'subtitle': subtitle,
        'image_url': image_url,
        'buttons': buttons
    }


def create_postback_button(title: str, payload: str) -> Dict:
    """
    Tạo postback button
    
    Args:
        title: Text hiển thị trên button
        payload: Data được gửi khi user click
        
    Returns:
        Dict: Postback button object
    """
    return {
        'type': 'postback',
        'title': title,
        'payload': payload
    }


def create_url_button(title: str, url: str, webview_height_ratio: str = 'tall') -> Dict:
    """
    Tạo URL button
    
    Args:
        title: Text hiển thị trên button
        url: URL để mở
        webview_height_ratio: Chiều cao webview ('compact', 'tall', 'full')
        
    Returns:
        Dict: URL button object
    """
    return {
        'type': 'web_url',
        'title': title,
        'url': url,
        'webview_height_ratio': webview_height_ratio
    }


def validate_message_data(message_data: Dict) -> bool:
    """
    Kiểm tra tính hợp lệ của message data
    
    Args:
        message_data: Data tin nhắn cần kiểm tra
        
    Returns:
        bool: True nếu hợp lệ, False nếu không
    """
    try:
        # Kiểm tra cấu trúc cơ bản
        if 'recipient' not in message_data or 'message' not in message_data:
            return False
            
        # Kiểm tra recipient có ID
        recipient = message_data['recipient']
        if 'id' not in recipient or not recipient['id']:
            return False
            
        # Kiểm tra message có content
        message = message_data['message']
        if not any(key in message for key in ['text', 'attachment', 'quick_replies']):
            return False
            
        return True
        
    except Exception as e:
        logger.error(f"Lỗi validate message data: {e}")
        return False


def log_message_event(event: Dict, event_type: str = 'received'):
    """
    Log chi tiết message event
    
    Args:
        event: Message event data
        event_type: Loại event ('received', 'sent', 'error')
    """
    try:
        sender_id = event.get('sender', {}).get('id', 'unknown')
        recipient_id = event.get('recipient', {}).get('id', 'unknown')
        timestamp = event.get('timestamp', 'unknown')
        
        logger.info(f"[{event_type.upper()}] Message - From: {sender_id}, To: {recipient_id}, Time: {timestamp}")
        
        if 'message' in event:
            message = event['message']
            text = message.get('text', '')
            if text:
                logger.info(f"Text: {text}")
                
        elif 'postback' in event:
            postback = event['postback']
            payload = postback.get('payload', '')
            logger.info(f"Postback: {payload}")
            
    except Exception as e:
        logger.error(f"Lỗi log message event: {e}")


def format_response_time(start_time, end_time):
    """
    Tính toán và format thời gian phản hồi
    
    Args:
        start_time: Thời gian bắt đầu
        end_time: Thời gian kết thúc
        
    Returns:
        str: Thời gian phản hồi đã format
    """
    response_time = (end_time - start_time).total_seconds()
    
    if response_time < 1:
        return f"{response_time * 1000:.0f}ms"
    else:
        return f"{response_time:.2f}s"