"""
Facebook Messenger Webhook Server
Webhook để nhận và phản hồi tin nhắn từ Facebook Messenger
"""

import os
import json
from flask import Flask, request, jsonify
import requests
import hashlib
import hmac
import logging
from datetime import datetime

# Khởi tạo Flask app
app = Flask(__name__)

# Cấu hình logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Cấu hình từ biến môi trường
VERIFY_TOKEN = os.getenv('VERIFY_TOKEN', 'your_verify_token_here')
PAGE_ACCESS_TOKEN = os.getenv('PAGE_ACCESS_TOKEN', 'your_page_access_token_here')
APP_SECRET = os.getenv('APP_SECRET', 'your_app_secret_here')

# URL API của Facebook
FACEBOOK_API_URL = 'https://graph.facebook.com/v17.0/me/messages'


def verify_webhook_signature(payload, signature):
    """
    Xác thực chữ ký webhook từ Facebook
    """
    if not signature:
        return False
    
    try:
        # Tạo chữ ký mong đợi
        expected_signature = hmac.new(
            APP_SECRET.encode('utf-8'),
            payload,
            hashlib.sha1
        ).hexdigest()
        
        # So sánh chữ ký
        return hmac.compare_digest(f"sha1={expected_signature}", signature)
    except Exception as e:
        logger.error(f"Lỗi xác thực chữ ký: {e}")
        return False


@app.route('/webhook', methods=['GET'])
def webhook_verify():
    """
    Xác thực webhook với Facebook
    """
    mode = request.args.get('hub.mode')
    token = request.args.get('hub.verify_token')
    challenge = request.args.get('hub.challenge')
    
    if mode == 'subscribe' and token == VERIFY_TOKEN:
        logger.info("Webhook đã được xác thực thành công!")
        return challenge, 200
    else:
        logger.warning("Xác thực webhook thất bại")
        return "Forbidden", 403


@app.route('/webhook', methods=['POST'])
def webhook_handler():
    """
    Xử lý webhook từ Facebook Messenger
    """
    # Lấy chữ ký từ header
    signature = request.headers.get('X-Hub-Signature')
    
    # Xác thực chữ ký
    if not verify_webhook_signature(request.data, signature):
        logger.warning("Chữ ký webhook không hợp lệ")
        return "Unauthorized", 401
    
    try:
        data = request.get_json()
        logger.info(f"Nhận webhook: {json.dumps(data, indent=2)}")
        
        # Xử lý từng entry
        for entry in data.get('entry', []):
            for messaging_event in entry.get('messaging', []):
                handle_message(messaging_event)
        
        return "OK", 200
        
    except Exception as e:
        logger.error(f"Lỗi xử lý webhook: {e}")
        return "Internal Server Error", 500


def handle_message(messaging_event):
    """
    Xử lý tin nhắn từ người dùng
    """
    try:
        sender_id = messaging_event.get('sender', {}).get('id')
        
        # Xử lý tin nhắn văn bản
        if 'message' in messaging_event:
            message = messaging_event['message']
            
            # Bỏ qua tin nhắn echo (tin nhắn do bot gửi)
            if message.get('is_echo'):
                return
            
            message_text = message.get('text', '').lower()
            logger.info(f"Tin nhắn từ {sender_id}: {message_text}")
            
            # Tạo phản hồi dựa trên nội dung tin nhắn
            response_text = generate_response(message_text)
            send_message(sender_id, response_text)
        
        # Xử lý postback (nút bấm)
        elif 'postback' in messaging_event:
            postback = messaging_event['postback']
            payload = postback.get('payload')
            logger.info(f"Postback từ {sender_id}: {payload}")
            
            # Xử lý postback
            response_text = handle_postback(payload)
            send_message(sender_id, response_text)
            
    except Exception as e:
        logger.error(f"Lỗi xử lý tin nhắn: {e}")


def generate_response(message_text):
    """
    Tạo phản hồi tự động dựa trên tin nhắn người dùng
    """
    message_text = message_text.lower().strip()
    
    # Các phản hồi mẫu
    responses = {
        'hello': 'Xin chào! Tôi là chatbot tự động. Tôi có thể giúp gì cho bạn?',
        'hi': 'Chào bạn! Có điều gì tôi có thể hỗ trợ không?',
        'help': 'Tôi có thể giúp bạn:\n- Trả lời câu hỏi thường gặp\n- Cung cấp thông tin sản phẩm\n- Hỗ trợ kỹ thuật cơ bản',
        'bye': 'Tạm biệt! Hẹn gặp lại bạn!',
        'thanks': 'Không có gì! Rất vui được giúp đỡ bạn.',
        'thank you': 'Không có gì! Rất vui được giúp đỡ bạn.'
    }
    
    # Tìm phản hồi phù hợp
    for keyword, response in responses.items():
        if keyword in message_text:
            return response
    
    # Phản hồi mặc định
    return f"Cảm ơn bạn đã nhắn tin: '{message_text}'. Tôi sẽ ghi nhận và phản hồi sớm nhất có thể!"


def handle_postback(payload):
    """
    Xử lý postback từ nút bấm
    """
    postback_responses = {
        'GET_STARTED': 'Chào mừng bạn đến với chatbot của chúng tôi! Tôi có thể giúp gì cho bạn?',
        'HELP': 'Đây là các tính năng tôi có thể hỗ trợ:\n- Trả lời câu hỏi\n- Cung cấp thông tin\n- Hỗ trợ kỹ thuật',
        'CONTACT': 'Bạn có thể liên hệ với chúng tôi qua:\n📞 Hotline: 1900-xxxx\n📧 Email: support@example.com'
    }
    
    return postback_responses.get(payload, 'Cảm ơn bạn đã sử dụng dịch vụ!')


def send_message(recipient_id, message_text):
    """
    Gửi tin nhắn đến người dùng
    """
    try:
        message_data = {
            'recipient': {'id': recipient_id},
            'message': {'text': message_text}
        }
        
        headers = {
            'Content-Type': 'application/json'
        }
        
        params = {
            'access_token': PAGE_ACCESS_TOKEN
        }
        
        response = requests.post(
            FACEBOOK_API_URL,
            json=message_data,
            headers=headers,
            params=params
        )
        
        if response.status_code == 200:
            logger.info(f"Đã gửi tin nhắn thành công đến {recipient_id}")
        else:
            logger.error(f"Lỗi gửi tin nhắn: {response.status_code} - {response.text}")
            
    except Exception as e:
        logger.error(f"Lỗi gửi tin nhắn: {e}")


def send_quick_reply(recipient_id, text, quick_replies):
    """
    Gửi tin nhắn với quick reply buttons
    """
    try:
        message_data = {
            'recipient': {'id': recipient_id},
            'message': {
                'text': text,
                'quick_replies': quick_replies
            }
        }
        
        headers = {'Content-Type': 'application/json'}
        params = {'access_token': PAGE_ACCESS_TOKEN}
        
        response = requests.post(
            FACEBOOK_API_URL,
            json=message_data,
            headers=headers,
            params=params
        )
        
        if response.status_code == 200:
            logger.info(f"Đã gửi quick reply thành công đến {recipient_id}")
        else:
            logger.error(f"Lỗi gửi quick reply: {response.status_code} - {response.text}")
            
    except Exception as e:
        logger.error(f"Lỗi gửi quick reply: {e}")


@app.route('/health', methods=['GET'])
def health_check():
    """
    Endpoint kiểm tra sức khỏe server
    """
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'service': 'Facebook Messenger Webhook'
    })


@app.route('/', methods=['GET'])
def home():
    """
    Trang chủ
    """
    return jsonify({
        'message': 'Facebook Messenger Webhook Server đang hoạt động!',
        'endpoints': {
            'webhook': '/webhook',
            'health': '/health'
        }
    })


if __name__ == '__main__':
    # Kiểm tra biến môi trường
    if VERIFY_TOKEN == 'your_verify_token_here':
        logger.warning("Chưa cài đặt VERIFY_TOKEN!")
    
    if PAGE_ACCESS_TOKEN == 'your_page_access_token_here':
        logger.warning("Chưa cài đặt PAGE_ACCESS_TOKEN!")
    
    # Chạy server
    port = int(os.getenv('PORT', 5000))
    debug_mode = os.getenv('DEBUG', 'False').lower() == 'true'
    
    logger.info(f"Khởi động server trên port {port}")
    app.run(host='0.0.0.0', port=port, debug=debug_mode)