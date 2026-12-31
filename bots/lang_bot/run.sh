#!/system/bin/sh
# Запуск LangBot (нужен Python: включи Linux/Alpine в MargyCode или запусти на ПК)
cd "$(dirname "$0")" || exit 1
python3 -m pip install -r requirements.txt 2>/dev/null
python3 bot.py
