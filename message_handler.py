"""
Message handler module - xử lý các loại tin nhắn khác nhau
"""

import logging
import json
from typing import Dict, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class MessageHandler:
    """
    Class xử lý các loại tin nhắn từ Facebook Messenger
    """
    
    def __init__(self):
        """
        Khởi tạo MessageHandler
        """
        self.message_processors = {
            'text': self.process_text_message,
            'postback': self.process_postback,
            'quick_reply': self.process_quick_reply,
            'attachment': self.process_attachment
        }
        
        # Từ khóa và phản hồi tự động
        self.auto_responses = {
            'greeting': {
                'keywords': ['hello', 'hi', 'chào', 'xin chào', 'hey'],
                'responses': [
                    'Xin chào! Tôi là chatbot tự động của công ty.',
                    'Chào bạn! Tôi có thể giúp gì cho bạn?',
                    'Hello! Rất vui được hỗ trợ bạn hôm nay.'
                ]
            },
            'help': {
                'keywords': ['help', 'giúp đỡ', 'hỗ trợ', 'trợ giúp'],
                'responses': [
                    'Tôi có thể giúp bạn:\n• Trả lời câu hỏi thường gặp\n• Cung cấp thông tin sản phẩm\n• Hỗ trợ kỹ thuật cơ bản\n• Kết nối với nhân viên hỗ trợ'
                ]
            },
            'goodbye': {
                'keywords': ['bye', 'tạm biệt', 'goodbye', 'see you'],
                'responses': [
                    'Tạm biệt! Hẹn gặp lại bạn!',
                    'Chúc bạn một ngày tốt lành!',
                    'Cảm ơn bạn đã sử dụng dịch vụ. Tạm biệt!'
                ]
            },
            'thanks': {
                'keywords': ['thanks', 'thank you', 'cảm ơn', 'cám ơn'],
                'responses': [
                    'Không có gì! Rất vui được giúp đỡ bạn.',
                    'Cảm ơn bạn! Tôi luôn sẵn sàng hỗ trợ.',
                    'Rất vui khi có thể giúp bạn!'
                ]
            }
        }
    
    def handle_messaging_event(self, messaging_event: Dict) -> Optional[Dict]:
        """
        Xử lý messaging event từ Facebook
        
        Args:
            messaging_event: Event data từ webhook
            
        Returns:
            Optional[Dict]: Response message nếu có
        """
        try:
            sender_id = messaging_event.get('sender', {}).get('id')
            if not sender_id:
                logger.warning("Không tìm thấy sender ID")
                return None
            
            # Xác định loại message
            if 'message' in messaging_event:
                message = messaging_event['message']
                
                # Bỏ qua echo messages
                if message.get('is_echo'):
                    return None
                
                # Xử lý text message
                if 'text' in message:
                    return self.process_text_message(sender_id, message['text'])
                
                # Xử lý quick reply
                elif 'quick_reply' in message:
                    return self.process_quick_reply(sender_id, message['quick_reply'])
                
                # Xử lý attachments
                elif 'attachments' in message:
                    return self.process_attachment(sender_id, message['attachments'])
            
            # Xử lý postback
            elif 'postback' in messaging_event:
                postback = messaging_event['postback']
                return self.process_postback(sender_id, postback)
            
            return None
            
        except Exception as e:
            logger.error(f"Lỗi xử lý messaging event: {e}")
            return None
    
    def process_text_message(self, sender_id: str, text: str) -> Dict:
        """
        Xử lý tin nhắn văn bản
        
        Args:
            sender_id: ID người gửi
            text: Nội dung tin nhắn
            
        Returns:
            Dict: Response message
        """
        logger.info(f"Xử lý tin nhắn văn bản từ {sender_id}: {text}")
        
        # Normalize text
        normalized_text = text.lower().strip()
        
        # Tìm phản hồi tự động
        response_text = self.find_auto_response(normalized_text)
        
        if not response_text:
            # Phản hồi mặc định với AI hoặc rule-based
            response_text = self.generate_default_response(text)
        
        return {
            'recipient': {'id': sender_id},
            'message': {'text': response_text}
        }
    
    def process_postback(self, sender_id: str, postback: Dict) -> Dict:
        """
        Xử lý postback từ buttons
        
        Args:
            sender_id: ID người gửi
            postback: Postback data
            
        Returns:
            Dict: Response message
        """
        payload = postback.get('payload', '')
        logger.info(f"Xử lý postback từ {sender_id}: {payload}")
        
        postback_responses = {
            'GET_STARTED': self.handle_get_started,
            'MAIN_MENU': self.handle_main_menu,
            'HELP': self.handle_help_request,
            'CONTACT': self.handle_contact_request,
            'PRODUCT_INFO': self.handle_product_info,
            'SUPPORT': self.handle_support_request
        }
        
        handler = postback_responses.get(payload)
        if handler:
            return handler(sender_id)
        else:
            return {
                'recipient': {'id': sender_id},
                'message': {'text': f'Cảm ơn bạn đã sử dụng tính năng: {payload}'}
            }
    
    def process_quick_reply(self, sender_id: str, quick_reply: Dict) -> Dict:
        """
        Xử lý quick reply response
        
        Args:
            sender_id: ID người gửi
            quick_reply: Quick reply data
            
        Returns:
            Dict: Response message
        """
        payload = quick_reply.get('payload', '')
        logger.info(f"Xử lý quick reply từ {sender_id}: {payload}")
        
        # Xử lý giống postback
        return self.process_postback(sender_id, {'payload': payload})
    
    def process_attachment(self, sender_id: str, attachments: List[Dict]) -> Dict:
        """
        Xử lý attachments (hình ảnh, file, v.v.)
        
        Args:
            sender_id: ID người gửi
            attachments: Danh sách attachments
            
        Returns:
            Dict: Response message
        """
        logger.info(f"Nhận attachment từ {sender_id}: {len(attachments)} files")
        
        response_text = "Cảm ơn bạn đã gửi file. "
        
        for attachment in attachments:
            attachment_type = attachment.get('type', 'unknown')
            
            if attachment_type == 'image':
                response_text += "Tôi đã nhận được hình ảnh của bạn. "
            elif attachment_type == 'video':
                response_text += "Tôi đã nhận được video của bạn. "
            elif attachment_type == 'audio':
                response_text += "Tôi đã nhận được file âm thanh của bạn. "
            elif attachment_type == 'file':
                response_text += "Tôi đã nhận được file của bạn. "
        
        response_text += "Tôi sẽ xem xét và phản hồi sớm nhất có thể!"
        
        return {
            'recipient': {'id': sender_id},
            'message': {'text': response_text}
        }
    
    def find_auto_response(self, text: str) -> Optional[str]:
        """
        Tìm phản hồi tự động dựa trên từ khóa
        
        Args:
            text: Tin nhắn đã normalize
            
        Returns:
            Optional[str]: Phản hồi tự động nếu tìm thấy
        """
        import random
        
        for category, data in self.auto_responses.items():
            for keyword in data['keywords']:
                if keyword in text:
                    return random.choice(data['responses'])
        
        return None
    
    def generate_default_response(self, original_text: str) -> str:
        """
        Tạo phản hồi mặc định
        
        Args:
            original_text: Tin nhắn gốc
            
        Returns:
            str: Phản hồi mặc định
        """
        responses = [
            f"Cảm ơn bạn đã nhắn: '{original_text}'. Tôi sẽ ghi nhận và phản hồi sớm!",
            "Tôi đã nhận được tin nhắn của bạn. Nhân viên hỗ trợ sẽ liên hệ lại sớm nhất.",
            "Cảm ơn bạn đã liên hệ! Chúng tôi sẽ xem xét và phản hồi trong thời gian sớm nhất."
        ]
        
        import random
        return random.choice(responses)
    
    def handle_get_started(self, sender_id: str) -> Dict:
        """Xử lý GET_STARTED postback"""
        return {
            'recipient': {'id': sender_id},
            'message': {
                'text': '🎉 Chào mừng bạn đến với chatbot của chúng tôi!\n\nTôi có thể giúp bạn:\n• Trả lời câu hỏi\n• Cung cấp thông tin sản phẩm\n• Hỗ trợ kỹ thuật\n• Kết nối với nhân viên\n\nHãy cho tôi biết bạn cần gì nhé!',
                'quick_replies': [
                    {'content_type': 'text', 'title': '🆘 Trợ giúp', 'payload': 'HELP'},
                    {'content_type': 'text', 'title': '📞 Liên hệ', 'payload': 'CONTACT'},
                    {'content_type': 'text', 'title': '📦 Sản phẩm', 'payload': 'PRODUCT_INFO'}
                ]
            }
        }
    
    def handle_main_menu(self, sender_id: str) -> Dict:
        """Xử lý MAIN_MENU postback"""
        return self.handle_get_started(sender_id)
    
    def handle_help_request(self, sender_id: str) -> Dict:
        """Xử lý yêu cầu trợ giúp"""
        return {
            'recipient': {'id': sender_id},
            'message': {
                'text': '🆘 **HƯỚNG DẪN SỬ DỤNG**\n\n• Gửi tin nhắn bất kỳ để được hỗ trợ\n• Sử dụng menu nhanh bên dưới\n• Gọi hotline: 1900-xxxx\n• Email: support@company.com\n\n⏰ Thời gian hỗ trợ: 8:00 - 22:00 hàng ngày',
                'quick_replies': [
                    {'content_type': 'text', 'title': '📞 Liên hệ', 'payload': 'CONTACT'},
                    {'content_type': 'text', 'title': '🔙 Quay lại', 'payload': 'MAIN_MENU'}
                ]
            }
        }
    
    def handle_contact_request(self, sender_id: str) -> Dict:
        """Xử lý yêu cầu liên hệ"""
        return {
            'recipient': {'id': sender_id},
            'message': {
                'text': '📞 **THÔNG TIN LIÊN HỆ**\n\n🏢 **Công ty ABC**\n📍 Địa chỉ: 123 Đường ABC, Quận XYZ, TP.HCM\n📞 Hotline: 1900-xxxx\n📧 Email: support@company.com\n🌐 Website: www.company.com\n\n⏰ **Giờ làm việc:**\n• Thứ 2-6: 8:00 - 18:00\n• Thứ 7: 8:00 - 12:00\n• Chủ nhật: Nghỉ',
                'quick_replies': [
                    {'content_type': 'text', 'title': '🆘 Trợ giúp', 'payload': 'SUPPORT'},
                    {'content_type': 'text', 'title': '🔙 Quay lại', 'payload': 'MAIN_MENU'}
                ]
            }
        }
    
    def handle_product_info(self, sender_id: str) -> Dict:
        """Xử lý yêu cầu thông tin sản phẩm"""
        return {
            'recipient': {'id': sender_id},
            'message': {
                'text': '📦 **THÔNG TIN SẢN PHẨM**\n\nChúng tôi cung cấp:\n\n🔹 Sản phẩm A - Giá: 100,000đ\n🔹 Sản phẩm B - Giá: 200,000đ\n🔹 Sản phẩm C - Giá: 300,000đ\n\n✅ **Ưu đãi:**\n• Miễn phí ship đơn > 500k\n• Giảm 10% khách hàng mới\n• Bảo hành 12 tháng\n\nHãy cho chúng tôi biết bạn quan tâm đến sản phẩm nào!',
                'quick_replies': [
                    {'content_type': 'text', 'title': '💰 Báo giá', 'payload': 'GET_QUOTE'},
                    {'content_type': 'text', 'title': '📞 Tư vấn', 'payload': 'CONTACT'},
                    {'content_type': 'text', 'title': '🔙 Quay lại', 'payload': 'MAIN_MENU'}
                ]
            }
        }
    
    def handle_support_request(self, sender_id: str) -> Dict:
        """Xử lý yêu cầu hỗ trợ"""
        return {
            'recipient': {'id': sender_id},
            'message': {
                'text': '🆘 **HỖ TRỢ KỸ THUẬT**\n\nVui lòng mô tả vấn đề bạn gặp phải, tôi sẽ:\n\n✅ Hỗ trợ ngay lập tức nếu có thể\n✅ Chuyển cho chuyên viên kỹ thuật\n✅ Hẹn lịch hỗ trợ trực tiếp\n\n📝 **Thông tin cần thiết:**\n• Mô tả chi tiết vấn đề\n• Thời gian xảy ra\n• Ảnh chụp màn hình (nếu có)\n\nHãy gửi thông tin để được hỗ trợ tốt nhất!',
                'quick_replies': [
                    {'content_type': 'text', 'title': '📞 Gọi ngay', 'payload': 'CALL_NOW'},
                    {'content_type': 'text', 'title': '📧 Gửi email', 'payload': 'SEND_EMAIL'},
                    {'content_type': 'text', 'title': '🔙 Quay lại', 'payload': 'MAIN_MENU'}
                ]
            }
        }