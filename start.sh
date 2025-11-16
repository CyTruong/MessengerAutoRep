#!/bin/bash

# Script khởi động cho development
echo "🚀 Khởi động Facebook Messenger Webhook Server..."

# Kích hoạt virtual environment
source .venv/Scripts/activate 2>/dev/null || source .venv/bin/activate 2>/dev/null || echo "⚠️  Không tìm thấy virtual environment"

# Cài đặt dependencies nếu chưa có
if [ ! -f ".venv/installed" ]; then
    echo "📦 Cài đặt dependencies..."
    pip install -r requirements.txt
    touch .venv/installed
fi

# Kiểm tra file .env
if [ ! -f ".env" ]; then
    echo "📝 Tạo file .env từ template..."
    cp .env.example .env
    echo "⚠️  Vui lòng chỉnh sửa file .env với thông tin Facebook App của bạn"
fi

# Chạy server
echo "🌐 Khởi động server tại http://localhost:5000"
python main.py