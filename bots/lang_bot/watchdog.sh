#!/system/bin/sh
# Watchdog LangBot: serveo-туннель умирает каждые ~10 минут (лимит анонимных) —
# watchdog сам поднимает новый туннель, обновляет WEBAPP_URL в .env и перезапускает бота.
# Проверка каждые 45 секунд: curl текущего WEBAPP_URL (и наличие _serve.py).

trap '' HUP  # не умирать от закрытия родительского шелла
cd /storage/emulated/0/GeekHub/bots/lang_bot || exit 1
APK=$(pm path cat.narezany.margycode 2>/dev/null | sed 's/package://')
APPDIR=$(dirname "$APK")
L="$APPDIR/lib/arm64/libproot.so"
R=/data/data/cat.narezany.margycode/files/linux/rootfs.new
export PROOT_TMP_DIR=/data/data/cat.narezany.margycode/cache/tmp/opencode/proottmp
mkdir -p "$PROOT_TMP_DIR"
export PROOT_LOADER="$APPDIR/lib/arm64/libprootloader.so"
PROOT="$L -R $R -b /storage/emulated/0/GeekHub:/GeekHub"

start_tunnel() {
  for p in $(pgrep -f serveo.net 2>/dev/null); do kill "$p" 2>/dev/null; done
  sleep 1
  : > tunnel.log
  nohup $PROOT /usr/bin/ssh -l langbot -o StrictHostKeyChecking=no \
    -o UserKnownHostsFile=/dev/null -o ServerAliveInterval=30 \
    -R 80:127.0.0.1:8080 serveo.net > tunnel.log 2>&1 &
  URL=""; i=0
  while [ $i -lt 15 ]; do
    URL=$(grep -o "https://[a-z0-9.-]*serveousercontent.com" tunnel.log 2>/dev/null | head -1)
    [ -n "$URL" ] && break
    sleep 2; i=$((i+1))
  done
  [ -n "$URL" ] || return 1
  sed -i "s|^WEBAPP_URL=.*|WEBAPP_URL=$URL|" .env
  echo "[$(date)] tunnel=$URL" >> watchdog.log
  return 0
}

restart_bot() {
  for p in $(pgrep -f "python3 -u bot\.py" 2>/dev/null); do
    pp=$(awk '/PPid/{print $2}' /proc/$p/status 2>/dev/null)
    kill "$p" $pp 2>/dev/null
  done
  sleep 1
  nohup $PROOT -w /GeekHub/bots/lang_bot /usr/bin/python3 -u bot.py > bot.log 2>&1 &
  echo "[$(date)] bot restarted" >> watchdog.log
}

ensure_serve() {
  pgrep -f "python3 -u _serve\.py" >/dev/null 2>&1 && return 0
  nohup $PROOT -w /GeekHub/bots/lang_bot /usr/bin/python3 -u _serve.py > webapp.log 2>&1 &
  echo "[$(date)] _serve restarted" >> watchdog.log
}

echo "[$(date)] watchdog start" >> watchdog.log
while true; do
  ensure_serve
  URL=$(grep -o "WEBAPP_URL=.*" .env 2>/dev/null | cut -d= -f2-)
  CODE=$(curl -s -m 12 -o /dev/null -w "%{http_code}" "$URL/index.html" 2>/dev/null)
  if [ "$CODE" != "200" ]; then
    echo "[$(date)] tunnel down (HTTP $CODE), reviving..." >> watchdog.log
    if start_tunnel; then restart_bot; fi
  fi
  sleep 45
done
