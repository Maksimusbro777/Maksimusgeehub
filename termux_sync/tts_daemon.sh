#!/system/bin/sh
# Озвучка ответов MargyCode через Termux.
# Запуск в Termux:  sh /sdcard/Download/tts_daemon.sh
Q=/storage/emulated/0/GeekHub/tts_queue
mkdir -p "$Q" 2>/dev/null
termux-wake-lock 2>/dev/null
while true; do
  for f in "$Q"/*.txt; do
    [ -f "$f" ] || continue
    txt="$(cat "$f")"
    rm -f "$f"
    [ -n "$txt" ] || continue
    if command -v termux-tts-speak >/dev/null 2>&1; then
      termux-tts-speak -l ru -r 1.0 "$txt" >/dev/null 2>&1
    else
      mp3="$Q/.cur_$$.mp3"
      curl -s -m 25 -A "Mozilla/5.0" --get "https://translate.google.com/translate_tts" \
        --data-urlencode "ie=UTF-8" --data-urlencode "client=tw-ob" \
        --data-urlencode "tl=ru" --data-urlencode "q=$txt" -o "$mp3"
      mpv --no-video --really-quiet "$mp3" </dev/null >/dev/null 2>&1
      rm -f "$mp3"
    fi
  done
  sleep 1
done
