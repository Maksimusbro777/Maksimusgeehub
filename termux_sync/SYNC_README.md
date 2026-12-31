# GeekHub ↔ Termux Sync

Синхронизация проекта GeekHub с Termux.

## Структура
```
/storage/emulated/0/GeekHub/termux_sync/
├── learning/     # Уроки Python
├── bots/         # Бот-примеры (включая bot.py)
├── tts_daemon.sh # Скрипт озвучки (Termux)
├── ozvuchka_margycode_tz.md # ТЗ на озвучку
├── ai_newfile.py # Пример AI файла
└── main.py       # Основной файл GeekHub
```

## Как синхронизировать

### Способ 1: Ручной cp (если Termux ещё не запущен)
1. Файлы уже скопированы в `/storage/emulated/0/GeekHub/termux_sync/`
2. Когда Termux запустишь — скопируй оттуда в домашнюю директорию Termux:
   ```
   termux-setup-storage  # один раз, разреши доступ к памяти
   ```
   Затем скопируй:
   ```
   cp -r /sdcard/GeekHub/termux_sync ~/
   ```
   Или просто открой Termux и файлы будут в `/data/data/com.termux/files/home/termux_sync/`

### Способ 2: Автоматический скрипт синхронизации
В Termux выполни один раз:
```
pkg install -y coreutils
```
Затем создай скрипт синхронизации:
```
cat > $HOME/sync_geekhub.sh <<'EOF'
#!/data/data/com.termux/bin/sh
# Синхронизация GeekHub с Termux
SRC="/sdcard/GeekHub/termux_sync"
DST="$HOME/geekhub"

mkdir -p "$DST"

# Основные файлы
cp -r "$SRC"/learning "$DST/"
cp -r "$SRC"/bots "$DST/"
cp -r "$SRC"/*.py "$DST/"
cp -r "$SRC"/*.sh "$DST/"
cp -r "$SRC"/*.md "$DST/"

echo "✅ GeekHub synced to Termux: $DST"
EOF
chmod +x $HOME/sync_geekhub.sh
```

### Что можно делать в Termux после синхронизации
- Запускать уроки: `python3 learning/lesson1.py`
- Запускать бота: `python3 bots/bot.py` (есть BOT_TOKEN в .env)
- Озвучка: `sh tts_daemon.sh` (потом запустить nohup)
- Читать ТЗ: `cat ozvuchka_margycode_tz.md`

## Обновление
При изменении файлов в GeekHub повторно запускай скрипт синхронизации или копируй изменения вручную.
