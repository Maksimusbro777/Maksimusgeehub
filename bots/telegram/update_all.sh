#!/data/data/com.termux/files/usr/bin/bash
set -e

echo "🔄 Обновляем пакеты Termux..."
pkg update -y && pkg upgrade -y

echo "🐍 Обновляем pip и TTS-библиотеки..."
python -m pip install --upgrade edge-tts requests pyTelegramBotAPI

echo "🧹 Чистим кэш и временные файлы..."
TTS_COUNT=$(find tts_temp -maxdepth 1 -type f 2>/dev/null | wc -l)
rm -rf tts_temp/* ~/.cache/pip/*
pkg clean -y >/dev/null 2>&1 || true

echo "📁 Проверяем синтаксис проекта..."
python -m py_compile main.py core/router.py modules/voice.py

echo "📊 Отчёт: удалено временных TTS-файлов: ${TTS_COUNT}, кэш pip и pkg очищен."
