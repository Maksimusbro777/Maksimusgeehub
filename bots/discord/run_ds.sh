#!/data/data/com.termux/files/usr/bin/bash

BOT_SCRIPT="ds_bot_ai.py"

# 1. Защита от двойного запуска
if pgrep -f "$BOT_SCRIPT" > /dev/null; then
    echo "⚠️ Бот уже запущен! Двойной запуск заблокирован."
    exit 1
fi

echo "🚀 Запускаю бота с автоперезапуском..."

# 2. Бесконечный цикл перезапуска
while true; do
    python "$BOT_SCRIPT"
    echo "❌ Бот упал или был остановлен. Перезапуск через 10 секунд..."
    sleep 10
done
