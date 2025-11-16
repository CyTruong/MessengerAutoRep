"""
Enhanced Flask App với tích hợp MessageHandler
"""

import os
import json
from flask import Flask, request, jsonify
import requests
import hashlib
import hmac
import logging
from datetime import datetime
from message_handler import MessageHandler

# Khởi tạo Flask app
app = Flask(__name__)

# Cấu hình logging với encoding UTF-8
import sys
import io

# Tạo custom stream handler với UTF-8 encoding
class UTF8StreamHandler(logging.StreamHandler):
    def __init__(self):
        # Tạo stream với UTF-8 encoding
        if sys.stdout.encoding != 'utf-8':
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
        super().__init__(sys.stdout)

# Cấu hình logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('webhook.log', encoding='utf-8'),
        UTF8StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    logger.warning("python-dotenv not installed, using environment variables only")

# Cấu hình từ biến môi trường
VERIFY_TOKEN = os.getenv('VERIFY_TOKEN', 'your_verify_token_here')
PAGE_ACCESS_TOKEN = os.getenv('PAGE_ACCESS_TOKEN', 'your_page_access_token_here')
APP_SECRET = os.getenv('APP_SECRET', 'your_app_secret_here')

# URL API của Facebook
FACEBOOK_API_URL = 'https://graph.facebook.com/v17.0/me/messages'

# Khởi tạo MessageHandler
message_handler = MessageHandler()


def verify_webhook_signature(payload, signature):
    """Xác thực chữ ký webhook từ Facebook"""
    if not signature or APP_SECRET == 'your_app_secret_here':
        logger.warning("Signature verification skipped - APP_SECRET not configured")
        return True
    
    try:
        expected_signature = hmac.new(
            APP_SECRET.encode('utf-8'),
            payload,
            hashlib.sha1
        ).hexdigest()
        
        return hmac.compare_digest(f"sha1={expected_signature}", signature)
    except Exception as e:
        logger.error(f"Lỗi xác thực chữ ký: {e}")
        return False


@app.route('/webhook', methods=['GET'])
def webhook_verify():
    """Xác thực webhook với Facebook"""
    mode = request.args.get('hub.mode')
    token = request.args.get('hub.verify_token')
    challenge = request.args.get('hub.challenge')
    
    logger.info(f"Webhook verification request - Mode: {mode}, Token: {token}")
    
    if mode == 'subscribe' and token == VERIFY_TOKEN:
        logger.info("[WEBHOOK] Webhook đã được xác thực thành công!")
        return challenge, 200
    else:
        logger.warning("[WEBHOOK] Xác thực webhook thất bại")
        return "Forbidden", 403


@app.route('/webhook', methods=['POST'])
def webhook_handler():
    """Xử lý webhook từ Facebook Messenger"""
    signature = request.headers.get('X-Hub-Signature')
    
    if not verify_webhook_signature(request.data, signature):
        logger.warning("[SECURITY] Chữ ký webhook không hợp lệ")
        return "Unauthorized", 401
    
    try:
        data = request.get_json()
        logger.info("[WEBHOOK] Nhận webhook data")
        
        # Xử lý từng entry
        for entry in data.get('entry', []):
            for messaging_event in entry.get('messaging', []):
                # Sử dụng MessageHandler để xử lý
                response_message = message_handler.handle_messaging_event(messaging_event)
                
                if response_message:
                    send_facebook_message(response_message)
        
        return "OK", 200
        
    except Exception as e:
        logger.error(f"[ERROR] Lỗi xử lý webhook: {e}")
        return "Internal Server Error", 500


def send_facebook_message(message_data):
    """Gửi tin nhắn đến Facebook"""
    try:
        headers = {'Content-Type': 'application/json'}
        params = {'access_token': PAGE_ACCESS_TOKEN}
        
        response = requests.post(
            FACEBOOK_API_URL,
            json=message_data,
            headers=headers,
            params=params
        )
        
        if response.status_code == 200:
            recipient_id = message_data.get('recipient', {}).get('id', 'unknown')
            logger.info(f"[SUCCESS] Đã gửi tin nhắn thành công đến {recipient_id}")
        else:
            logger.error(f"[ERROR] Lỗi gửi tin nhắn: {response.status_code} - {response.text}")
            
    except Exception as e:
        logger.error(f"[ERROR] Exception khi gửi tin nhắn: {e}")


@app.route('/health', methods=['GET'])
def health_check():
    """Endpoint kiểm tra sức khỏe server"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'service': 'Facebook Messenger Webhook',
        'version': '1.0.0',
        'config_status': {
            'verify_token_set': VERIFY_TOKEN != 'your_verify_token_here',
            'page_token_set': PAGE_ACCESS_TOKEN != 'your_page_access_token_here',
            'app_secret_set': APP_SECRET != 'your_app_secret_here'
        }
    })


@app.route('/', methods=['GET'])
def home():
    """Trang chủ"""
    return jsonify({
        'message': 'Facebook Messenger Webhook Server đang hoạt động!',
        'service': 'Messenger Auto Reply Bot',
        'version': '1.0.0',
        'endpoints': {
            'webhook_verify': 'GET /webhook',
            'webhook_handler': 'POST /webhook',
            'health_check': 'GET /health',
            'test_message': 'POST /test'
        },
        'documentation': 'Xem README.md để biết cách cấu hình và sử dụng'
    })


@app.route('/test', methods=['POST'])
def test_message():
    """Endpoint test để kiểm tra message handler"""
    try:
        data = request.get_json()
        test_event = data.get('messaging_event', {})
        
        if not test_event:
            return jsonify({
                'error': 'Cần cung cấp messaging_event trong request body'
            }), 400
        
        # Xử lý với MessageHandler
        response_message = message_handler.handle_messaging_event(test_event)
        
        return jsonify({
            'input': test_event,
            'response': response_message,
            'status': 'success'
        })
        
    except Exception as e:
        logger.error(f"Test error: {e}")
        return jsonify({
            'error': str(e),
            'status': 'error'
        }), 500


@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'error': 'Endpoint không tồn tại',
        'available_endpoints': ['/webhook', '/health', '/', '/test']
    }), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        'error': 'Lỗi server nội bộ',
        'message': 'Vui lòng kiểm tra logs để biết chi tiết'
    }), 500


if __name__ == '__main__':
    # Kiểm tra cấu hình
    logger.info("[STARTUP] Khởi động Facebook Messenger Webhook Server...")
    
    config_issues = []
    if VERIFY_TOKEN == 'your_verify_token_here':
        config_issues.append("VERIFY_TOKEN")
    if PAGE_ACCESS_TOKEN == 'your_page_access_token_here':
        config_issues.append("PAGE_ACCESS_TOKEN")
    if APP_SECRET == 'your_app_secret_here':
        config_issues.append("APP_SECRET")
    
    if config_issues:
        logger.warning(f"[CONFIG] Chưa cấu hình: {', '.join(config_issues)}")
        logger.warning("[CONFIG] Vui lòng tạo file .env và cấu hình các biến môi trường")
    else:
        logger.info("[CONFIG] Tất cả cấu hình đã sẵn sàng!")
    
    # Chạy server
    port = int(os.getenv('PORT', 5000))
    debug_mode = os.getenv('DEBUG', 'True').lower() == 'true'
    
    logger.info(f"[SERVER] Server sẽ chạy tại: http://localhost:{port}")
    logger.info(f"[SERVER] Debug mode: {debug_mode}")
    
    app.run(host='0.0.0.0', port=port, debug=debug_mode)