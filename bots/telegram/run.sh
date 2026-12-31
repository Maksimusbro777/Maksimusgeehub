#!/bin/bash
cd ~/maksimus
while true; do
    echo "$(date) — запуск бота"
    python main.py
    echo "$(date) — бот упал, перезапуск через 5 сек"
    sleep 5
done
