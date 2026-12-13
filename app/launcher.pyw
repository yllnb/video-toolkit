# -*- coding: utf-8 -*-
"""无窗口启动器: 启动本地服务并打开浏览器。"""
import os
import sys
import time
import subprocess
import webbrowser
import urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
PY = BASE / "venv" / "Scripts" / "python.exe"
SERVER = BASE / "app" / "server.py"
LOG = BASE / "logs" / "server.log"
URL = "http://127.0.0.1:8765/"

# 构造干净环境(移除会干扰下载的代理变量)
env = os.environ.copy()
for k in ["HTTP_PROXY", "http_proxy", "HTTPS_PROXY", "https_proxy",
          "ALL_PROXY", "all_proxy"]:
    env.pop(k, None)


def is_running():
    try:
        with urllib.request.urlopen(URL, timeout=2) as r:
            return r.status == 200
    except Exception:
        return False


if not is_running():
    LOG.parent.mkdir(exist_ok=True)
    lf = open(LOG, "a", encoding="utf-8")
    subprocess.Popen(
        [str(PY), str(SERVER)],
        cwd=str(BASE), env=env,
        stdout=lf, stderr=subprocess.STDOUT,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    # 等待服务就绪
    for _ in range(30):
        if is_running():
            break
        time.sleep(0.3)

# 用默认浏览器打开界面
webbrowser.open(URL)
