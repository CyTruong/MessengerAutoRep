@echo off
REM Script khởi động cho Windows

echo 🚀 Khởi động Facebook Messenger Webhook Server...

REM Kích hoạt virtual environment
call .venv\Scripts\activate.bat

REM Kiểm tra file .env
if not exist .env (
    echo 📝 Tạo file .env từ template...
    copy .env.example .env
    echo ⚠️  Vui lòng chỉnh sửa file .env với thông tin Facebook App của bạn
)

REM Chạy server
echo 🌐 Khởi động server tại http://localhost:5000
python main.py

pause