# 🤖 Telegram AI Assistant Bot (DS2API + DeepSeek)

Bot Telegram AI Assistant, dùng **DS2API** để chuyển DeepSeek thành API miễn phí.
Ghi nhớ cuộc trò chuyện, giúp giao tiếp với team Ấn Độ.

## Tính năng

- 🧠 Ghi nhớ toàn bộ cuộc trò chuyện (SQLite)
- 🌐 Dịch thuật Việt ↔ Anh
- 📧 Viết email/chat chuyên nghiệp cho team Ấn Độ
- 🇮🇳 Tư vấn văn hóa làm việc Ấn Độ
- 💬 Trả lời mọi câu hỏi như ChatGPT
- 🆓 Miễn phí (dùng DeepSeek qua DS2API)

## Setup

### 1. Tải DS2API binary

Tải từ: https://github.com/CJackHwang/ds2api/releases

Giải nén và copy file `ds2api` vào thư mục project.

### 2. Tạo Telegram Bot

1. Mở Telegram, tìm `@BotFather`
2. Gửi `/newbot`
3. Đặt tên + username (kết thúc bằng `bot`)
4. Copy token nhận được

### 3. Tài khoản DeepSeek

Cần tài khoản DeepSeek (đăng ký tại https://chat.deepseek.com).

### 4. Cấu hình

```bash
cd telegram-ai-bot

# Tạo .env
cp .env.example .env
# Sửa .env: điền TELEGRAM_BOT_TOKEN

# Tạo config.json
cp config.example.json config.json
# Sửa config.json: điền email + password DeepSeek
```

### 5. Chạy

```bash
./run.sh
```

Script sẽ:
1. Khởi động DS2API server (port 5001)
2. Khởi động Telegram bot
3. Tự dừng cả 2 khi Ctrl+C

## Lệnh bot

| Lệnh | Mô tả |
|------|-------|
| `/start` | Bắt đầu |
| `/clear` | Xóa lịch sử chat |
| `/history` | Xem thống kê |
| `/help` | Hướng dẫn |

## Cấu trúc

```
├── bot.py              # Telegram bot
├── database.py         # SQLite memory
├── config.example.json # Template config DS2API
├── .env.example        # Template env
├── requirements.txt    # Python deps
├── run.sh              # Start script
└── README.md
```
