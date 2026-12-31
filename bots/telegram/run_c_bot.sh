#!/data/data/com.termux/files/usr/bin/bash
# Запуск C-teach бота в Termux (перезапуск при падении — как в run_tg.sh)
cd "$(dirname "$0")" || exit 1
termux-wake-lock 2>/dev/null || true
while true; do
  python3 c_teach_bot.py
  echo "❌ Бот упал. Перезапуск через 10 секунд..."
  sleep 10
done
