"""
Test script để kiểm tra webhook và message handler
"""

import json
import requests
import time

# URL của webhook server
BASE_URL = "http://localhost:5000"

def test_server_health():
    """Test health check endpoint"""
    print("🔍 Testing server health...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"✅ Health check: {response.status_code}")
        print(json.dumps(response.json(), indent=2, ensure_ascii=False))
        return True
    except requests.exceptions.ConnectionError:
        print("❌ Server không chạy! Hãy khởi động server trước.")
        return False

def test_webhook_verification():
    """Test webhook verification"""
    print("\n🔍 Testing webhook verification...")
    
    # Test với token đúng
    params = {
        'hub.mode': 'subscribe',
        'hub.verify_token': 'messenger_webhook_verify_123456',
        'hub.challenge': 'test_challenge_12345'
    }
    
    try:
        response = requests.get(f"{BASE_URL}/webhook", params=params)
        print(f"✅ Webhook verification (correct token): {response.status_code}")
        if response.status_code == 200:
            print(f"Challenge response: {response.text}")
        else:
            print(f"Response: {response.text}")
    except Exception as e:
        print(f"❌ Error: {e}")

    # Test với token sai
    params['hub.verify_token'] = 'wrong_token'
    try:
        response = requests.get(f"{BASE_URL}/webhook", params=params)
        print(f"🔒 Webhook verification (wrong token): {response.status_code}")
    except Exception as e:
        print(f"❌ Error: {e}")

def test_message_handler():
    """Test message handling"""
    print("\n🔍 Testing message handler...")
    
    # Test cases
    test_cases = [
        {
            "name": "Text message - Hello",
            "messaging_event": {
                "sender": {"id": "test_user_123"},
                "recipient": {"id": "test_page_456"},
                "timestamp": int(time.time() * 1000),
                "message": {
                    "mid": "test_mid_1",
                    "text": "Hello"
                }
            }
        },
        {
            "name": "Text message - Help",
            "messaging_event": {
                "sender": {"id": "test_user_123"},
                "recipient": {"id": "test_page_456"},
                "timestamp": int(time.time() * 1000),
                "message": {
                    "mid": "test_mid_2",
                    "text": "Help me please"
                }
            }
        },
        {
            "name": "Postback - GET_STARTED",
            "messaging_event": {
                "sender": {"id": "test_user_123"},
                "recipient": {"id": "test_page_456"},
                "timestamp": int(time.time() * 1000),
                "postback": {
                    "payload": "GET_STARTED",
                    "title": "Get Started"
                }
            }
        },
        {
            "name": "Quick Reply - HELP",
            "messaging_event": {
                "sender": {"id": "test_user_123"},
                "recipient": {"id": "test_page_456"},
                "timestamp": int(time.time() * 1000),
                "message": {
                    "mid": "test_mid_3",
                    "text": "Help",
                    "quick_reply": {
                        "payload": "HELP"
                    }
                }
            }
        },
        {
            "name": "Random message",
            "messaging_event": {
                "sender": {"id": "test_user_123"},
                "recipient": {"id": "test_page_456"},
                "timestamp": int(time.time() * 1000),
                "message": {
                    "mid": "test_mid_4",
                    "text": "Tôi muốn biết thông tin sản phẩm của bạn"
                }
            }
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n📝 Test {i}: {test_case['name']}")
        
        try:
            response = requests.post(
                f"{BASE_URL}/test",
                json=test_case,
                headers={'Content-Type': 'application/json'}
            )
            
            print(f"Status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                if result.get('response'):
                    message_text = result['response'].get('message', {}).get('text', 'No text')
                    print(f"✅ Response: {message_text[:100]}...")
                    
                    # Nếu có quick_replies
                    quick_replies = result['response'].get('message', {}).get('quick_replies', [])
                    if quick_replies:
                        print(f"🔘 Quick replies: {[qr.get('title') for qr in quick_replies]}")
                else:
                    print("❌ No response generated")
            else:
                print(f"❌ Error: {response.text}")
                
        except Exception as e:
            print(f"❌ Exception: {e}")

def test_webhook_post():
    """Test webhook POST với sample Facebook data"""
    print("\n🔍 Testing webhook POST...")
    
    # Sample Facebook webhook data
    facebook_data = {
        "object": "page",
        "entry": [
            {
                "id": "test_page_id",
                "time": int(time.time() * 1000),
                "messaging": [
                    {
                        "sender": {"id": "test_user_123"},
                        "recipient": {"id": "test_page_456"},
                        "timestamp": int(time.time() * 1000),
                        "message": {
                            "mid": "test_webhook_mid",
                            "text": "Xin chào! Tôi cần hỗ trợ"
                        }
                    }
                ]
            }
        ]
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/webhook",
            json=facebook_data,
            headers={'Content-Type': 'application/json'}
        )
        
        print(f"✅ Webhook POST: {response.status_code}")
        print(f"Response: {response.text}")
        
    except Exception as e:
        print(f"❌ Error: {e}")

def main():
    """Chạy tất cả tests"""
    print("🧪 FACEBOOK MESSENGER WEBHOOK TESTING")
    print("=" * 50)
    
    # Test server health
    if not test_server_health():
        print("\n❌ Server không sẵn sàng. Vui lòng:")
        print("1. Chạy: python main.py")
        print("2. Đợi server khởi động")
        print("3. Chạy lại test này")
        return
    
    # Test webhook verification
    test_webhook_verification()
    
    # Test message handler
    test_message_handler()
    
    # Test webhook POST
    test_webhook_post()
    
    print("\n" + "=" * 50)
    print("✅ Testing hoàn thành!")
    print("\n📝 Các bước tiếp theo:")
    print("1. Cấu hình Facebook App và lấy tokens")
    print("2. Cập nhật file .env với tokens thực")
    print("3. Deploy lên server public (Heroku, Railway, etc.)")
    print("4. Cấu hình webhook URL trong Facebook App")

if __name__ == "__main__":
    main()