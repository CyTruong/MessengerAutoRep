# Facebook Messenger Auto Reply Bot

Webhook server cho Facebook Messenger để nhận và tự động phản hồi tin nhắn.

## Tính năng

- ✅ Webhook verification với Facebook
- ✅ Nhận và xử lý tin nhắn từ Facebook Messenger
- ✅ Tự động phản hồi dựa trên từ khóa
- ✅ Hỗ trợ Quick Replies và Postback buttons
- ✅ Xử lý attachments (hình ảnh, file)
- ✅ Logging chi tiết
- ✅ Xác thực chữ ký webhook
- ✅ Cấu hình linh hoạt qua biến môi trường

## Cài đặt

### 1. Clone dự án và cài đặt dependencies

```bash
# Di chuyển vào thư mục dự án
cd e:\Workspace_pycharm\MessengerAutoRep

# Kích hoạt môi trường ảo (nếu chưa)
.venv\Scripts\activate

# Cài đặt dependencies
pip install -r requirements.txt
```

### 2. Cấu hình Facebook App

1. **Tạo Facebook App:**
   - Truy cập [Facebook Developers](https://developers.facebook.com/)
   - Tạo app mới, chọn loại "Business"
   - Thêm sản phẩm "Messenger"

2. **Cấu hình Webhook:**
   - URL: `https://yourdomain.com/webhook`
   - Verify Token: Tự đặt (sẽ dùng trong `.env`)
   - Subscribe: `messages`, `messaging_postbacks`

3. **Lấy tokens:**
   - Page Access Token từ Messenger settings
   - App Secret từ App settings

### 3. Cấu hình môi trường

```bash
# Copy file cấu hình mẫu
copy .env.example .env

# Chỉnh sửa file .env với thông tin thực
```

**File `.env`:**
```bash
VERIFY_TOKEN=your_unique_verify_token_123
PAGE_ACCESS_TOKEN=your_page_access_token_from_facebook
APP_SECRET=your_app_secret_from_facebook
PORT=5000
DEBUG=False
```

## Chạy ứng dụng

### Development (Local)

```bash
# Kích hoạt môi trường ảo
.venv\Scripts\activate

# Chạy Flask development server
python app.py
```

Server sẽ chạy tại: `http://localhost:5000`

### Production

```bash
# Sử dụng Gunicorn cho production
pip install gunicorn
gunicorn --bind 0.0.0.0:5000 --workers 4 app:app
```

## Endpoints

- `GET /` - Trang chủ và thông tin API
- `GET /webhook` - Xác thực webhook với Facebook
- `POST /webhook` - Nhận tin nhắn từ Facebook Messenger
- `GET /health` - Health check endpoint

## Kiểm tra webhook

1. **Local testing với ngrok:**
```bash
# Cài đặt ngrok
# Chạy ngrok để expose local server
ngrok http 5000

# Sử dụng URL ngrok để cấu hình webhook Facebook
```

2. **Test webhook verification:**
```bash
curl "http://localhost:5000/webhook?hub.mode=subscribe&hub.verify_token=your_verify_token&hub.challenge=test_challenge"
```

## Cấu trúc dự án

```
MessengerAutoRep/
├── app.py                 # Main Flask application
├── config.py             # Configuration management
├── message_handler.py    # Message processing logic
├── utils.py             # Utility functions
├── requirements.txt     # Python dependencies
├── .env.example        # Environment variables template
├── .env                # Your actual environment variables (don't commit)
└── README.md           # This file
```

## Tùy chỉnh phản hồi

### Thêm phản hồi tự động mới

Chỉnh sửa `message_handler.py`, thêm vào `auto_responses`:

```python
'new_category': {
    'keywords': ['keyword1', 'keyword2'],
    'responses': [
        'Phản hồi 1',
        'Phản hồi 2'
    ]
}
```

### Thêm postback handlers

Thêm vào `postback_responses` trong `process_postback()`:

```python
'NEW_PAYLOAD': self.handle_new_feature
```

## Deployment

### Heroku

1. Tạo `Procfile`:
```
web: gunicorn app:app --bind 0.0.0.0:$PORT
```

2. Deploy:
```bash
git add .
git commit -m "Initial commit"
heroku create your-app-name
git push heroku main
```

### Railway/Render

1. Kết nối repository với platform
2. Cấu hình biến môi trường
3. Deploy automatically

## Logging

Logs được ghi chi tiết bao gồm:
- Webhook verification
- Tin nhắn nhận được
- Phản hồi được gửi
- Errors và warnings

## Bảo mật

- ✅ Xác thực chữ ký webhook từ Facebook
- ✅ Validate dữ liệu đầu vào
- ✅ Rate limiting (có thể thêm)
- ✅ HTTPS required cho production

## Troubleshooting

### 1. Webhook verification failed
- Kiểm tra `VERIFY_TOKEN` trong `.env`
- Đảm bảo URL webhook đúng format

### 2. Không nhận được tin nhắn
- Kiểm tra webhook subscription events
- Verify `APP_SECRET` và signature validation

### 3. Không gửi được tin nhắn
- Kiểm tra `PAGE_ACCESS_TOKEN`
- Verify page permissions

## Phát triển thêm

### Tích hợp AI/ChatGPT
```python
# Trong message_handler.py
def generate_ai_response(self, text):
    # Tích hợp OpenAI API
    # hoặc các AI service khác
    pass
```

### Database integration
```python
# Lưu trữ conversations, user data
# SQLite, PostgreSQL, MongoDB...
```

### Analytics
```python
# Theo dõi metrics:
# - Số lượng tin nhắn
# - Response time
# - User engagement
```

## License

MIT License - Sử dụng tự do cho mục đích cá nhân và thương mại.

## Support

Nếu gặp vấn đề, vui lòng:
1. Kiểm tra logs trong console
2. Verify cấu hình Facebook App
3. Test với ngrok trước khi deploy production