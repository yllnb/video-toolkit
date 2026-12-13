# 视频工具集 · 本地版

> 一站式视频下载与处理工具。完全本地运行，**无授权锁、无联网验证、无试用期**，所有数据只保存在你自己的电脑上。

基于开源项目构建：[yt-dlp](https://github.com/yt-dlp/yt-dlp) · [f2](https://github.com/Johnserf-Seed/f2) · [DrissionPage](https://github.com/g1879/DrissionPage) · [FFmpeg](https://ffmpeg.org/)

![界面预览](docs/preview.png)

## 为什么做这个

市面上部分「视频搬运」工具把开源内核套壳后，加了硬编码的到期时间锁和服务端授权，功能被锁住还要收费。本项目采用完全相同的开源内核，去掉一切授权层，把能力交还给用户——本地运行，源码透明，随便用。

## 功能

| 模块 | 说明 | 底层实现 |
|---|---|---|
| 📱 抖音搬家 | 抖音视频/图集下载、去水印，支持主页/作品/合集；可配 Cookie 下载点赞、收藏内容 | yt-dlp 抖音内核（附 f2 提供完整批量能力） |
| 🌐 多平台下载 | YouTube、Bilibili、TikTok、小红书、微博等上千平台，清晰度可选、批量下载 | yt-dlp + yt-dlp-ejs |
| ✂️ 视频去重 | 水平/垂直翻转、旋转、变速、边缘裁剪、色彩微调等差异化处理 | FFmpeg |
| 🚀 多平台发布 | 打开抖音/小红书/B站/快手官方创作中心，登录态保存在本地 | DrissionPage |

所有任务都有实时日志和任务历史，界面里可以直接查看进度和结果。

## 详细文档

每个功能都有独立的详细文档：

| 文档 | 内容 |
|---|---|
| [01 · 抖音搬家](docs/01-douyin.md) | 链接类型、下载模式、Cookie 三种配法、f2 批量命令、FAQ |
| [02 · 多平台下载](docs/02-download.md) | 支持平台、清晰度选择、批量下载、Cookie/代理、命令行进阶 |
| [03 · 视频去重](docs/03-process.md) | 各项滤镜说明、常见去重组合、FFmpeg 命令示例 |
| [04 · 多平台发布](docs/04-publish.md) | 支持平台、登录态管理、多平台文案建议、风控说明 |
| [视频教程脚本](docs/VIDEO-TUTORIAL.md) | 3 分钟演示视频的分镜脚本与录制建议 |
| [GIF 快速演示](docs/quickstart.gif) | 启动 → 下载 → 进度 → 完成 的动图演示 |

参与开发请阅读 [CONTRIBUTING.md](CONTRIBUTING.md)，版本变更见 [CHANGELOG.md](CHANGELOG.md)。

![快速演示](docs/quickstart.gif)

## 安装

### 环境要求

- Windows 10/11（macOS/Linux 也可运行核心下载功能）
- Python 3.9+
- **FFmpeg**（视频合并与去重处理需要）；安装后确保在 PATH 中，或用 `winget install Gyan.FFmpeg`

### 步骤

```bash
# 1. 克隆项目
git clone https://github.com/yllnb/video-toolkit.git
cd video-toolkit

# 2. 创建虚拟环境
python -m venv venv

# 3. 激活虚拟环境
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 4. 安装依赖
pip install -r requirements.txt
```

### 启动

**方式一（Windows 推荐）**：双击运行 `启动工具集.vbs`，会自动启动服务并打开浏览器。

**方式二（通用）**：

```bash
python app/server.py
```

然后浏览器打开 **http://127.0.0.1:8765/**

服务只监听 `127.0.0.1`，不对外网暴露。

## 使用说明

### 抖音搬家
粘贴抖音分享文案或主页链接 → 选择模式（主页作品/单个作品/点赞/收藏/合集/音乐）→ 设置保存目录和数量 → 开始下载。下载公开作品可不填 Cookie；下载点赞/收藏/高画质内容需在浏览器登录后复制 Cookie 粘贴进去。

> 需要更强的批量能力（如按日期区间、增量下载、图文/直播），可用附带的 f2：
> `venv\Scripts\python.exe -m f2 dy -u "主页链接" -M post -p ./downloads`

### 多平台下载
粘贴视频链接（支持一行一个批量）→ 选择清晰度 → 可填 Cookie 文件路径和代理 → 开始下载。「仅解析信息」可先查看标题、作者、平台、时长。

### 视频去重
选择输入视频 → 勾选处理选项 → 设置速度 → 开始处理。输出默认在 `output/` 目录。常见去重组合：水平翻转 + 1.1x 变速 + 色彩微调。

### 多平台发布
选择视频、填写标题、勾选平台 → 点击「打开发布页面」。程序会在本地浏览器打开对应平台的官方创作中心（登录态保存在 `browser_profile/`）。**发布动作需你在浏览器中手动确认**——这样既能避免误发，也能降低账号风控风险。

## 目录结构

```
video-toolkit/
├── app/
│   ├── server.py            # Flask 后端，四大功能 API
│   ├── launcher.pyw         # 无窗口启动器（供快捷方式调用）
│   ├── publish_worker.py    # 发布辅助脚本
│   └── static/index.html    # 中文单页界面
├── docs/preview.png         # 界面预览图
├── 启动工具集.vbs           # Windows 一键启动
├── requirements.txt
└── README.md
```

下载文件在 `downloads/`，处理结果在 `output/`，运行日志在 `logs/`，浏览器登录态在 `browser_profile/`——这些目录都已在 `.gitignore` 中排除，不会上传你的个人数据。

## 常见问题

**Q：下载时提示 "ffmpeg is not installed"？**
A：安装 FFmpeg 并确保在 PATH 中。程序会自动探测其所在目录供 yt-dlp 合并音视频使用。

**Q：B站/YouTube 高画质下载失败？**
A：高画质通常需要登录。可将浏览器 Cookie 导出为 `cookies.txt`，在下载页填写其完整路径。

**Q：代理环境导致下载失败？**
A：启动器已自动清理 `HTTP_PROXY` 等环境变量以避免干扰。如需代理，请在界面的「代理」输入框显式指定。

**Q：发布为什么不能全自动？**
A：各平台风控严格，全自动批量发布极易触发封号。本项目选择打开官方页面、由用户手动确认，安全可控。

## 免责声明

- 本项目仅用于个人学习与合法用途，请遵守各平台的 service terms 与当地法律法规。
- 请尊重视频版权，仅下载你有权获取的内容，勿用于侵权或商业滥用。
- 使用本工具产生的任何后果（包括但不限于账号风险、版权纠纷）由使用者自行承担。
- 本项目与 AutoX 及原作者无任何关联，也不包含其任何商业授权代码。

## License

[MIT](LICENSE) © 2026 yllnb
