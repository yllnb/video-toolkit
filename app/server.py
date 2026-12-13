# -*- coding: utf-8 -*-
"""本地视频工具集后端 - 完全本地运行,无任何授权校验。
功能: 抖音搬家 / 多平台下载 / 视频去重 / 多平台发布
"""
import os
import sys
import json
import uuid
import time
import queue
import threading
import subprocess
import shutil
from pathlib import Path
from datetime import datetime

from flask import Flask, request, jsonify, send_from_directory, Response
from flask_cors import CORS

BASE = Path(__file__).resolve().parent.parent
DOWNLOADS = BASE / "downloads"
OUTPUT = BASE / "output"
LOGS = BASE / "logs"
for d in (DOWNLOADS, OUTPUT, LOGS):
    d.mkdir(exist_ok=True)

VENV_PY = BASE / "venv" / "Scripts" / "python.exe"
FFMPEG = "ffmpeg"

# 自动探测 ffmpeg 所在目录(供 yt-dlp 合并音视频用)
def _ffmpeg_dir():
    exe = shutil.which("ffmpeg")
    return str(Path(exe).parent) if exe else ""
FFMPEG_DIR = _ffmpeg_dir()

# 子进程环境:移除继承的代理变量,避免干扰下载工具的直连请求
# 用户如需代理,可在界面的"代理"输入框中显式指定
SUBPROC_ENV = os.environ.copy()
for _k in ["HTTP_PROXY", "http_proxy", "HTTPS_PROXY", "https_proxy",
           "ALL_PROXY", "all_proxy"]:
    SUBPROC_ENV.pop(_k, None)
SUBPROC_ENV["PYTHONIOENCODING"] = "utf-8"
SUBPROC_ENV["PYTHONUTF8"] = "1"

app = Flask(__name__, static_folder="static")
CORS(app)

# 任务注册表
TASKS = {}
TASKS_LOCK = threading.Lock()


def new_task(kind):
    tid = uuid.uuid4().hex[:12]
    t = {
        "id": tid,
        "kind": kind,
        "status": "running",
        "progress": 0,
        "logs": [],
        "start": datetime.now().strftime("%H:%M:%S"),
        "end": None,
        "result": None,
        "q": queue.Queue(),
    }
    with TASKS_LOCK:
        TASKS[tid] = t
    return tid


def log(tid, msg):
    with TASKS_LOCK:
        t = TASKS.get(tid)
    if not t:
        return
    line = f"[{datetime.now().strftime('%H:%M:%S')}] {msg}"
    t["logs"].append(line)
    t["q"].put(line)


def resolve_cookie(cookie, tid=None):
    """把 Cookie 输入解析为 yt-dlp 可用的参数。
    - 已存在的文件路径 -> cookiefile
    - 'browser:chrome' 形式 -> cookiesfrombrowser
    - Netscape 格式文本 -> 写入临时 cookie 文件
    返回 dict,可直接 update 到 ydl_opts。
    """
    if not cookie:
        return {}
    c = cookie.strip()
    if c.startswith("browser:"):
        return {"cookiesfrombrowser": (c.split(":", 1)[1].strip(),)}
    if Path(c).exists():
        return {"cookiefile": c}
    # 当作文本内容写入临时文件
    if "# Netscape HTTP Cookie File" not in c and "=".split(c)[0] == c:
        pass
    tmpdir = LOGS / "cookies"
    tmpdir.mkdir(parents=True, exist_ok=True)
    f = tmpdir / f"cookie_{uuid.uuid4().hex[:8]}.txt"
    header = "# Netscape HTTP Cookie File\n"
    body = c if "# Netscape HTTP Cookie File" in c else header + c + "\n"
    f.write_text(body, encoding="utf-8")
    if tid:
        log(tid, f"Cookie 已保存到临时文件: {f.name}")
    return {"cookiefile": str(f)}


class YdlLogger:
    """把 yt_dlp 的日志输出到任务日志。"""
    def __init__(self, tid):
        self.tid = tid
    def debug(self, msg):
        if msg.startswith("[download]"):
            log(self.tid, msg)
    def info(self, msg):
        log(self.tid, msg)
    def warning(self, msg):
        log(self.tid, "警告: " + str(msg))
    def error(self, msg):
        log(self.tid, "错误: " + str(msg))


def finish(tid, status="done", result=None):
    with TASKS_LOCK:
        t = TASKS.get(tid)
    if not t:
        return
    t["status"] = status
    t["progress"] = 100
    t["end"] = datetime.now().strftime("%H:%M:%S")
    t["result"] = result
    t["q"].put("__END__")


def run_cmd(tid, cmd, cwd=None, shell=False):
    """执行命令并实时把输出写入任务日志。"""
    log(tid, "$ " + " ".join(str(c) for c in cmd))
    try:
        p = subprocess.Popen(
            cmd, cwd=cwd, shell=shell, env=SUBPROC_ENV,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, encoding="utf-8", errors="replace",
            bufsize=1,
        )
        assert p.stdout is not None
        for line in p.stdout:
            line = line.rstrip()
            if line:
                log(tid, line)
        p.wait()
        return p.returncode
    except Exception as e:
        log(tid, f"ERROR: {e}")
        return -1


@app.route("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.route("/api/task/<tid>")
def task_status(tid):
    with TASKS_LOCK:
        t = TASKS.get(tid)
    if not t:
        return jsonify({"error": "task not found"}), 404
    return jsonify({
        "id": t["id"], "kind": t["kind"], "status": t["status"],
        "progress": t["progress"], "logs": t["logs"],
        "start": t["start"], "end": t["end"], "result": t["result"],
    })


@app.route("/api/task/<tid>/stream")
def task_stream(tid):
    with TASKS_LOCK:
        t = TASKS.get(tid)
    if not t:
        return Response("data: __END__\n\n", mimetype="text/event-stream")

    def gen():
        # 先推送已有日志
        for line in t["logs"]:
            yield f"data: {json.dumps({'line': line}, ensure_ascii=False)}\n\n"
        while True:
            try:
                line = t["q"].get(timeout=30)
            except queue.Empty:
                yield ": keepalive\n\n"
                continue
            if line == "__END__":
                yield f"data: {json.dumps({'done': True}, ensure_ascii=False)}\n\n"
                break
            yield f"data: {json.dumps({'line': line}, ensure_ascii=False)}\n\n"

    return Response(gen(), mimetype="text/event-stream",
                    headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


@app.route("/api/tasks")
def list_tasks():
    with TASKS_LOCK:
        items = []
        for t in TASKS.values():
            items.append({
                "id": t["id"], "kind": t["kind"], "status": t["status"],
                "start": t["start"], "end": t["end"],
                "log_count": len(t["logs"]),
            })
    items.reverse()
    return jsonify(items)


# ---------- 功能1: 抖音搬家 ----------
@app.route("/api/douyin", methods=["POST"])
def api_douyin():
    d = request.json or {}
    url = (d.get("url") or "").strip()
    mode = d.get("mode", "post")
    path = d.get("path") or str(DOWNLOADS)
    cookie = (d.get("cookie") or "").strip()
    music = bool(d.get("music", True))
    cover = bool(d.get("cover", True))
    desc = bool(d.get("desc", False))
    max_count = int(d.get("max_count", 0) or 0)
    if not url:
        return jsonify({"error": "请填写抖音链接"}), 400
    Path(path).mkdir(parents=True, exist_ok=True)

    tid = new_task("抖音搬家")

    def work():
        import yt_dlp
        log(tid, f"抖音模式: {mode} | 使用 yt-dlp 抖音内核(无需授权)")
        # 抖音链接列表:支持一行多个
        urls = [u.strip() for u in url.split("\n") if u.strip()]
        tpl = str(Path(path) / "%(uploader)s" / "%(title)s.%(ext)s")
        ydl_opts = {
            "format": "bestvideo+bestaudio/best",
            "outtmpl": tpl,
            "quiet": True,
            "socket_timeout": 30,
            "logger": YdlLogger(tid),
            "progress_hooks": [],
            "ffmpeg_location": FFMPEG_DIR,
        }
        ydl_opts.update(resolve_cookie(cookie, tid))

        def hook(p):
            if p.get("status") == "downloading":
                log(tid, f"下载中 {p.get('_percent_str','').strip()} {p.get('_speed_str','').strip()}")
            elif p.get("status") == "finished":
                log(tid, f"完成: {p.get('filename')}")

        ydl_opts["progress_hooks"] = [hook]
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download(urls)
            log(tid, "抖音下载完成。提示: 主页批量/点赞/收藏完整能力可用开源 f2 命令行(f2 dy)。")
            finish(tid, "done", {"path": path})
        except Exception as e:
            log(tid, f"ERROR: {e}")
            finish(tid, "error", {"error": str(e)})

    threading.Thread(target=work, daemon=True).start()
    return jsonify({"task_id": tid})


# ---------- 功能2: 多平台下载 ----------
@app.route("/api/download", methods=["POST"])
def api_download():
    d = request.json or {}
    url = (d.get("url") or "").strip()
    path = d.get("path") or str(DOWNLOADS)
    fmt = (d.get("format") or "bestvideo+bestaudio/best").strip()
    cookie = (d.get("cookie") or "").strip()
    proxy = (d.get("proxy") or "").strip()
    if not url:
        return jsonify({"error": "请填写视频链接"}), 400
    Path(path).mkdir(parents=True, exist_ok=True)

    tid = new_task("多平台下载")

    def work():
        # 进程内调用 yt_dlp API,日志通过钩子实时推送
        import yt_dlp
        tpl = str(Path(path) / "%(uploader)s" / "%(title)s.%(ext)s")
        ydl_opts = {
            "format": fmt,
            "outtmpl": tpl,
            "noplaylist": not d.get("playlist"),
            "quiet": True,
            "no_warnings": False,
            "socket_timeout": 30,
            "progress_hooks": [],
            "logger": YdlLogger(tid),
            "ffmpeg_location": FFMPEG_DIR,
        }
        ydl_opts.update(resolve_cookie(cookie, tid))
        if proxy:
            ydl_opts["proxy"] = proxy

        def hook(p):
            if p.get("status") == "downloading":
                pct = p.get("_percent_str", "").strip()
                speed = p.get("_speed_str", "").strip()
                log(tid, f"下载中 {pct} {speed}")
            elif p.get("status") == "finished":
                log(tid, f"下载完成: {p.get('filename')}")

        ydl_opts["progress_hooks"] = [hook]
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            log(tid, "全部任务完成")
            finish(tid, "done", {"path": path})
        except Exception as e:
            log(tid, f"ERROR: {e}")
            finish(tid, "error", {"error": str(e)})

    threading.Thread(target=work, daemon=True).start()
    return jsonify({"task_id": tid})


@app.route("/api/probe", methods=["POST"])
def api_probe():
    """只解析信息,不下载。"""
    d = request.json or {}
    url = (d.get("url") or "").strip()
    if not url:
        return jsonify({"error": "请填写链接"}), 400
    tid = new_task("链接解析")

    def work():
        # 直接在进程内调用 yt_dlp Python API,避免 fork 子进程
        import yt_dlp
        log(tid, "正在解析链接信息 ...")
        try:
            opts = {"quiet": True, "no_warnings": True, "skip_download": True,
                    "socket_timeout": 30}
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=False)
            result = {
                "title": info.get("title"),
                "uploader": info.get("uploader"),
                "duration": info.get("duration"),
                "platform": info.get("extractor_key"),
                "thumbnail": info.get("thumbnail"),
            }
            log(tid, f"标题: {result['title']}")
            log(tid, f"作者: {result['uploader']}")
            log(tid, f"平台: {result['platform']}")
            if result.get("duration"):
                log(tid, f"时长: {result['duration']} 秒")
            finish(tid, "done", result)
        except Exception as e:
            log(tid, f"ERROR: {e}")
            finish(tid, "error", {"error": str(e)})

    threading.Thread(target=work, daemon=True).start()
    return jsonify({"task_id": tid})


# ---------- 功能3: 视频去重处理 ----------
@app.route("/api/process", methods=["POST"])
def api_process():
    d = request.json or {}
    inp = (d.get("input") or "").strip()
    out = (d.get("output") or "").strip()
    if not inp or not Path(inp).exists():
        return jsonify({"error": "请选择存在的输入视频"}), 400
    if not out:
        out = str(OUTPUT / (Path(inp).stem + "_processed.mp4"))
    Path(out).parent.mkdir(parents=True, exist_ok=True)

    vf = []
    opts = d.get("options", {})
    if opts.get("hflip"):
        vf.append("hflip")
    if opts.get("mirror"):
        vf.append("transpose=1")
    speed = float(opts.get("speed", 1.0) or 1.0)
    if abs(speed - 1.0) > 0.001:
        vf.append(f"setpts={1.0/speed:.3f}*PTS")
    if opts.get("crop"):
        vf.append("crop=iw*0.95:ih*0.95:(iw-ow)/2:(ih-oh)/2,scale=iw:ih")
    if opts.get("flipv"):
        vf.append("vflip")
    # 轻微色彩微调(去重常用)
    if opts.get("color"):
        vf.append("eq=brightness=0.02:saturation=1.05:contrast=1.02")

    cmd = [FFMPEG, "-y", "-i", inp]
    if vf:
        cmd += ["-vf", ",".join(vf)]
    if speed and abs(speed - 1.0) > 0.001:
        cmd += ["-af", f"atempo={min(max(speed,0.5),2.0):.3f}"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
            "-c:a", "aac", "-movflags", "+faststart", out]

    tid = new_task("视频去重")

    def work():
        rc = run_cmd(tid, cmd)
        finish(tid, "done" if rc == 0 else "error",
               {"output": out, "returncode": rc})

    threading.Thread(target=work, daemon=True).start()
    return jsonify({"task_id": tid})


# ---------- 功能4: 多平台发布 ----------
@app.route("/api/publish", methods=["POST"])
def api_publish():
    d = request.json or {}
    video = (d.get("video") or "").strip()
    title = (d.get("title") or "").strip()
    platforms = d.get("platforms", [])
    if not video or not Path(video).exists():
        return jsonify({"error": "请选择存在的视频文件"}), 400
    if not platforms:
        return jsonify({"error": "请至少选择一个平台"}), 400

    tid = new_task("多平台发布")

    def work():
        log(tid, "发布功能通过在本地浏览器打开各平台官方创作中心完成。")
        log(tid, "首次使用需在浏览器中手动登录;发布动作请手动确认以避免风控。")
        PLAT = {
            "douyin": "https://creator.douyin.com/creator-micro/content/upload",
            "xiaohongshu": "https://creator.xiaohongshu.com/publish/publish",
            "bilibili": "https://member.bilibili.com/platform/upload/video/frame",
            "kuaishou": "https://cp.kuaishou.com/article/publish/video",
        }
        try:
            from DrissionPage import ChromiumPage, ChromiumOptions
            profile = BASE / "browser_profile"
            profile.mkdir(exist_ok=True)
            co = ChromiumOptions()
            co.set_user_data_path(str(profile))
            page = None
            for p in platforms:
                url = PLAT.get(p)
                if not url:
                    log(tid, f"跳过未知平台: {p}")
                    continue
                log(tid, f"打开 {p} 创作中心 ...")
                if page is None:
                    page = ChromiumPage(co)
                page.get(url)
                log(tid, f"已进入 {url}")
            log(tid, "浏览器已打开对应页面,请手动登录并完成发布。")
            finish(tid, "done", {"video": video, "title": title,
                                 "platforms": platforms})
        except Exception as e:
            log(tid, f"ERROR: {e}")
            finish(tid, "error", {"error": str(e)})

    threading.Thread(target=work, daemon=True).start()
    return jsonify({"task_id": tid})


# ---------- 文件浏览 ----------
@app.route("/api/paths")
def api_paths():
    """返回运行时目录,供前端使用(避免硬编码路径)。"""
    return jsonify({
        "base": str(BASE),
        "downloads": str(DOWNLOADS),
        "output": str(OUTPUT),
    })


@app.route("/api/browse")
def api_browse():
    p = request.args.get("path", str(BASE))
    try:
        p = Path(p)
        if not p.exists() or not p.is_dir():
            p = BASE
        items = []
        for x in sorted(p.iterdir(), key=lambda z: (not z.is_dir(), z.name.lower())):
            items.append({"name": x.name, "path": str(x), "dir": x.is_dir(),
                          "size": x.stat().st_size if x.is_file() else 0})
        return jsonify({"path": str(p), "parent": str(p.parent), "items": items})
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/open", methods=["POST"])
def api_open():
    d = request.json or {}
    p = Path(d.get("path", str(BASE)))
    try:
        if p.is_file():
            os.startfile(str(p))
        else:
            os.startfile(str(p))
        return jsonify({"ok": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/config", methods=["GET", "POST"])
def api_config():
    cfg_path = BASE / "config.json"
    if request.method == "POST":
        cfg_path.write_text(json.dumps(request.json or {}, ensure_ascii=False, indent=2),
                            encoding="utf-8")
        return jsonify({"ok": True})
    if cfg_path.exists():
        return jsonify(json.loads(cfg_path.read_text(encoding="utf-8")))
    return jsonify({})


if __name__ == "__main__":
    print("=" * 50)
    print("  本地视频工具集 已启动")
    print("  请在浏览器打开: http://127.0.0.1:8765")
    print("=" * 50)
    app.run(host="127.0.0.1", port=8765, threaded=True, debug=False)
