#!/bin/bash
# Start DS2API server + Telegram bot
set -e
cd "$(dirname "$0")"

echo "🚀 Starting DS2API server..."
./ds2api &
DS2API_PID=$!
sleep 2

# Check if DS2API started
if ! kill -0 $DS2API_PID 2>/dev/null; then
    echo "❌ DS2API failed to start!"
    exit 1
fi
echo "✅ DS2API running on http://127.0.0.1:5001"

# Cleanup on exit
trap "kill $DS2API_PID 2>/dev/null; echo 'Stopped.'" EXIT

echo "🤖 Starting Telegram bot..."
source venv/bin/activate
python bot.py
