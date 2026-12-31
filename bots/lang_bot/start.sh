#!/system/bin/sh
# Поднять LangBot + WebApp + туннель на этом телефоне (Android shell, не proot shell).
# Запуск:  sh /storage/emulated/0/GeekHub/bots/lang_bot/start.sh
# После перезагрузки телефона процессы умирают — запусти скрипт заново.
# URL туннеля при каждом старте новый: скрипт сам обновит WEBAPP_URL в .env и перезапустит бота.

cd /storage/emulated/0/GeekHub/bots/lang_bot || exit 1
APK=$(pm path cat.narezany.margycode 2>/dev/null | sed 's/package://')
L="$(dirname "$APK")/lib/arm64/libproot.so"
R=/data/data/cat.narezany.margycode/files/linux/rootfs.new
[ -f "$L" ] && [ -d "$R" ] || { echo "Не найден proot/rootfs MargyCode Linux"; exit 1; }

export PROOT_TMP_DIR=/data/data/cat.narezany.margycode/cache/tmp/opencode/proottmp
mkdir -p "$PROOT_TMP_DIR"
export PROOT_LOADER="$(dirname "$L")/libprootloader.so"
PROOT="$L -R $R -b /storage/emulated/0/GeekHub:/GeekHub"

# старые экземпляры (если есть): watchdog, python бота/сервера, потом proot и ssh
for p in $(pgrep -f watchdog.sh 2>/dev/null); do kill "$p" 2>/dev/null; done
for p in $(ps -A | grep "python3" | awk '{print $2}'); do kill "$p" 2>/dev/null; done
for p in $(ps -A | grep -E "libproot" | awk '{print $2}'); do kill "$p" 2>/dev/null; done
sleep 1

# 1) веб-сервер WebApp (однопоточный _serve.py — иначе proot падает на потоках)
nohup $PROOT -w /GeekHub/bots/lang_bot /usr/bin/python3 -u _serve.py > webapp.log 2>&1 &

# 2) туннель serveo -> https://*.serveousercontent.com
nohup $PROOT /usr/bin/ssh -l langbot -o StrictHostKeyChecking=no \
  -o UserKnownHostsFile=/dev/null -o ServerAliveInterval=30 \
  -R 80:127.0.0.1:8080 serveo.net > tunnel.log 2>&1 &

# 3) ждём адрес туннеля и прописываем в .env
URL=""
i=0
while [ $i -lt 20 ]; do
  URL=$(grep -o "https://[a-z0-9.-]*serveousercontent.com" tunnel.log 2>/dev/null | head -1)
  [ -n "$URL" ] && break
  sleep 2; i=$((i+1))
done
[ -n "$URL" ] || { echo "Туннель не поднялся, глянь tunnel.log"; exit 1; }
sed -i "s|^WEBAPP_URL=.*|WEBAPP_URL=$URL|" .env
echo "WEBAPP_URL=$URL"

# 4) бот (threaded=False в bot.py — обязательно на этом телефоне)
nohup $PROOT -w /GeekHub/bots/lang_bot /usr/bin/python3 -u bot.py > bot.log 2>&1 &

# 5) watchdog: serveo умирает каждые ~10 минут — он сам поднимет новый туннель,
#    обновит WEBAPP_URL и перезапустит бота. Если кнопка WebApp дала 502 — нажми в боте «🏠 Меню».
setsid nohup sh watchdog.sh > watchdog_out.log 2>&1 < /dev/null &
echo "LangBot + WebApp + watchdog запущены. Открой @SenseiCode_bot и жми /start"
