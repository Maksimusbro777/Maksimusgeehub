#!/data/data/com.termux/files/usr/bin/bash
termux-wake-lock
BOT_SCRIPT="main.py"

if pgrep -f "$BOT_SCRIPT" > /dev/null; then
    echo "⚠️ Бот уже запущен!"
    exit 1
fi

echo "🚀 Запускаю GeekHub ТГ-бота..."
while true; do
    python "$BOT_SCRIPT"
    echo "❌ Бот упал. Перезапуск через 10 секунд..."
    sleep 10
done
