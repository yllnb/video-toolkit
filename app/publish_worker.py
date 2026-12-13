# -*- coding: utf-8 -*-
"""多平台发布 worker - 使用 DrissionPage 接管本地 Chrome。
首次使用需在弹出的浏览器中手动扫码/登录,登录态会保存在本地用户目录。
"""
import sys
import json
import time
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
PROFILE = BASE / "browser_profile"
PROFILE.mkdir(exist_ok=True)

# 各平台上传页(仅使用官方创作中心,不做任何规避风控的行为)
PLATFORM_URLS = {
    "douyin": "https://creator.douyin.com/creator-micro/content/upload",
    "xiaohongshu": "https://creator.xiaohongshu.com/publish/publish",
    "bilibili": "https://member.bilibili.com/platform/upload/video/frame",
    "kuaishou": "https://cp.kuaishou.com/article/publish/video",
}


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def main(cfg):
    video = cfg["video"]
    title = cfg["title"]
    platforms = cfg["platforms"]

    from DrissionPage import ChromiumPage, ChromiumOptions

    co = ChromiumOptions()
    co.set_user_data_path(str(PROFILE))
    co.set_local_port(9333)

    page = None
    for p in platforms:
        url = PLATFORM_URLS.get(p)
        if not url:
            log(f"跳过未知平台: {p}")
            continue
        log(f"打开 {p} 创作中心 ...")
        try:
            if page is None:
                page = ChromiumPage(co)
            page.get(url)
            log(f"已进入 {url}")
            log("请在浏览器中完成登录,并手动选择视频文件、填写标题完成发布。")
            log("自动化仅负责打开页面,发布动作需你在浏览器中确认(避免误发与风控)。")
            time.sleep(2)
        except Exception as e:
            log(f"ERROR [{p}]: {e}")

    log("发布引导完成。浏览器保持打开,请继续手动操作。")
    # 不关闭浏览器,让用户继续操作
    time.sleep(3)


if __name__ == "__main__":
    cfg = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
    main(cfg)
