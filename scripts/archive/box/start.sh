# 没人用满 10 分钟就自己关掉；停在人机验证页时最多留两小时，等 Lia 来点
rm -f /data/profile/Singleton* /tmp/.X1-lock
Xvfb :1 -screen 0 1280x900x24 & sleep 1
openbox & x11vnc -display :1 -forever -shared -nopw -localhost -quiet >/tmp/vnc.log 2>&1 &
websockify --web /usr/share/novnc 6080 localhost:5900 >/tmp/novnc.log 2>&1 &
chromium --user-data-dir=/data/profile --no-first-run --no-default-browser-check --remote-debugging-port=9222 --remote-allow-origins=http://127.0.0.1:9222 --window-size=1280,900 about:blank &
trap 'kill -TERM %chromium; wait %chromium; exit' TERM INT
idle=0
while sleep 10 & wait $!; do
  if pgrep -f '^/usr/bin/python3 -u /tab.py' >/dev/null; then idle=0; else idle=$((idle + 10)); fi
  limit=600; /usr/bin/python3 /tab.py waiting && limit=7200
  [ $idle -ge $limit ] && break
done
kill -TERM %chromium; wait %chromium
