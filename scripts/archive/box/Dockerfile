# archive.today 用的虚拟屏幕：普通的有窗口 Chromium，不改浏览器特征。说明见 ../box.py
FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends chromium chromium-sandbox xvfb openbox x11vnc novnc websockify python3-websocket fonts-noto-cjk procps curl && rm -rf /var/lib/apt/lists/*
RUN useradd -m box && mkdir -p /data && chown box /data
COPY start.sh tab.py /
USER box
ENV DISPLAY=:1 LANG=C.UTF-8
CMD ["bash","/start.sh"]
