# Hướng dẫn thiết lập Facebook Messenger Bot

## 1. Tạo Facebook App

### Bước 1: Truy cập Facebook Developers
1. Truy cập [https://developers.facebook.com/](https://developers.facebook.com/)
2. Đăng nhập với tài khoản Facebook của bạn
3. Click **"My Apps"** > **"Create App"**

### Bước 2: Cấu hình App
1. Chọn **"Business"** làm app type
2. Điền thông tin:
   - **App Name**: Tên bot của bạn (ví dụ: "My Messenger Bot")
   - **App Contact Email**: Email của bạn
3. Click **"Create App"**

### Bước 3: Thêm Messenger Product
1. Trong dashboard, tìm **"Messenger"**
2. Click **"Set Up"** để thêm Messenger vào app

## 2. Cấu hình Facebook Page

### Tạo Facebook Page (nếu chưa có)
1. Truy cập [https://www.facebook.com/pages/create](https://www.facebook.com/pages/create)
2. Tạo page cho business của bạn
3. Hoàn thiện thông tin page

## 3. Lấy Page Access Token

### Trong Facebook App Dashboard:
1. Vào **Messenger** > **Settings**
2. Tìm mục **"Access Tokens"**
3. Chọn Facebook Page bạn muốn kết nối
4. Click **"Generate Token"**
5. **Copy token này** - đây là `PAGE_ACCESS_TOKEN`

⚠️ **Lưu ý**: Token này có thời hạn. Để có token vĩnh viễn, bạn cần submit app để review.

## 4. Lấy App Secret

### Trong Facebook App Dashboard:
1. Vào **Settings** > **Basic**
2. Tìm **"App Secret"**
3. Click **"Show"** và nhập password Facebook
4. **Copy secret này** - đây là `APP_SECRET`

## 5. Cấu hình Webhook

### Bước 1: Deploy ứng dụng
Bạn cần deploy ứng dụng lên một server public. Một số tùy chọn:

#### Option A: Heroku (Miễn phí)
```bash
# Cài đặt Heroku CLI
# Tạo app trên Heroku
heroku create your-app-name

# Deploy
git add .
git commit -m "Initial commit"
git push heroku main

# Cấu hình biến môi trường
heroku config:set VERIFY_TOKEN=your_verify_token
heroku config:set PAGE_ACCESS_TOKEN=your_page_token
heroku config:set APP_SECRET=your_app_secret
```

#### Option B: Railway
1. Kết nối GitHub repo với Railway
2. Deploy tự động
3. Cấu hình environment variables

#### Option C: ngrok (Testing)
```bash
# Chạy local server
python main.py

# Trong terminal khác
ngrok http 5000

# Sử dụng URL ngrok làm webhook URL
```

### Bước 2: Cấu hình Webhook trong Facebook
1. Trong **Messenger Settings**, tìm **"Webhooks"**
2. Click **"Add Callback URL"**
3. Điền thông tin:
   - **Callback URL**: `https://your-domain.com/webhook`
   - **Verify Token**: Token bạn đặt trong `.env` (VERIFY_TOKEN)
4. Subscribe to events:
   - ✅ `messages`
   - ✅ `messaging_postbacks`
   - ✅ `messaging_optins` (optional)
   - ✅ `messaging_deliveries` (optional)

### Bước 3: Subscribe Page to App
1. Trong **Messenger Settings**
2. Tìm **"Webhooks"** section
3. Click **"Add or Remove Pages"**
4. Chọn page bạn muốn kết nối
5. Subscribe các events cần thiết

## 6. Test Bot

### Test cơ bản:
1. Truy cập Facebook Page của bạn
2. Click **"Send Message"**
3. Gửi tin nhắn "Hello"
4. Bot sẽ tự động phản hồi

### Test với ngrok (local):
```bash
# Terminal 1: Chạy server
python main.py

# Terminal 2: Chạy ngrok
ngrok http 5000

# Sử dụng ngrok URL trong Facebook webhook settings
```

## 7. Cấu hình nâng cao

### Get Started Button:
```bash
curl -X POST "https://graph.facebook.com/v17.0/me/messenger_profile?access_token=PAGE_ACCESS_TOKEN" \
-H "Content-Type: application/json" \
-d '{
  "get_started":{
    "payload":"GET_STARTED"
  }
}'
```

### Persistent Menu:
```bash
curl -X POST "https://graph.facebook.com/v17.0/me/messenger_profile?access_token=PAGE_ACCESS_TOKEN" \
-H "Content-Type: application/json" \
-d '{
  "persistent_menu":[
    {
      "locale":"default",
      "composer_input_disabled":false,
      "call_to_actions":[
        {
          "title":"Menu chính",
          "type":"nested",
          "call_to_actions":[
            {
              "title":"Trợ giúp",
              "type":"postback",
              "payload":"HELP"
            },
            {
              "title":"Liên hệ",
              "type":"postback",
              "payload":"CONTACT"
            }
          ]
        }
      ]
    }
  ]
}'
```

## 8. Troubleshooting

### Lỗi thường gặp:

#### "Token validation failed"
- Kiểm tra VERIFY_TOKEN trong .env
- Đảm bảo VERIFY_TOKEN khớp với Facebook settings

#### "Invalid signature"
- Kiểm tra APP_SECRET
- Đảm bảo HTTPS cho production

#### "Permission denied"
- Kiểm tra PAGE_ACCESS_TOKEN
- Đảm bảo page đã subscribe webhook

#### Bot không phản hồi:
- Kiểm tra logs server
- Verify webhook đã subscribe đúng events
- Test với curl hoặc Postman

### Debug tools:
```bash
# Test webhook verification
curl "https://your-domain.com/webhook?hub.mode=subscribe&hub.verify_token=YOUR_VERIFY_TOKEN&hub.challenge=test"

# Check server health
curl https://your-domain.com/health

# Test message handler
curl -X POST https://your-domain.com/test \
-H "Content-Type: application/json" \
-d '{"messaging_event": {"sender": {"id": "test"}, "message": {"text": "hello"}}}'
```

## 9. Production Checklist

- [ ] Facebook App verified (cho production)
- [ ] HTTPS enabled
- [ ] Environment variables secure
- [ ] Error logging configured
- [ ] Rate limiting implemented
- [ ] Database for conversation history (optional)
- [ ] Analytics tracking (optional)
- [ ] Monitoring alerts setup

## 10. Tài liệu tham khảo

- [Facebook Messenger Platform](https://developers.facebook.com/docs/messenger-platform/)
- [Webhook Reference](https://developers.facebook.com/docs/messenger-platform/webhook)
- [Send API Reference](https://developers.facebook.com/docs/messenger-platform/send-messages)
- [Quick Start Guide](https://developers.facebook.com/docs/messenger-platform/getting-started/quick-start)