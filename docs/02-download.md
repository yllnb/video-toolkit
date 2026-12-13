# 02 · 多平台下载

基于 yt-dlp，支持 YouTube、Bilibili、TikTok、小红书、微博、Twitter 等上千个平台的视频下载。

---

## 快速上手（3 步）

1. 切到 **「多平台下载」** 标签
2. 粘贴视频链接（支持**一行一个**，批量下载）
3. 点 **「开始下载」**

不确定链接能不能解析？先点 **「仅解析信息」**，会显示标题、作者、平台、时长，不下载文件。

---

## 支持的主流平台

| 平台 | 支持情况 | 备注 |
|---|---|---|
| YouTube | ✅ | 高画质需 Cookie；已集成 yt-dlp-ejs 解密 |
| Bilibili | ✅ | 1080P 及以上需登录 |
| TikTok | ✅ | 部分内容需 Cookie |
| 抖音 | ✅ | 也可走「抖音搬家」标签 |
| 小红书 | ✅ | — |
| 微博 | ✅ | — |
| Twitter/X | ✅ | — |
| 快手 | ✅ | — |

> 完整列表见 [yt-dlp 支持站点](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md)，上千个站点基本都在内。

---

## 参数详解

### 清晰度格式

| 选项 | 说明 | 适用场景 |
|---|---|---|
| **最高画质（推荐）** | 视频+音频分开下载后合并，选最佳 | 想要最好画质（需 FFmpeg） |
| **最佳单文件** | 直接下单个文件，最快 | 快速下载、不想合并 |
| **限 1080P / 720P** | 限制分辨率上限 | 省空间、网速慢 |
| **仅音频** | 只提取音频 | 下载音乐、播客 |

### 批量下载
在链接框里**一行一个**链接，程序会依次下载。勾选「下载整个播放列表」可把一个合集中的全部视频都拉下来。

### Cookie
用于下载需要登录的内容（高画质、会员内容、私密视频）。三种填法：
```

browser:chrome          # 从本机 Chrome 自动读取（先关闭浏览器）
C:\path\to\cookies.txt  # Cookie 文件路径
# Netscape HTTP Cookie File ...  # 直接粘贴 Cookie 文本
```

### 代理
填 `http://127.0.0.1:7890` 这样的地址。程序启动时会自动清理系统代理变量以避免干扰，如需代理请在这里显式指定。

---

## 下载后的文件在哪

按 `downloads/作者名/视频标题.扩展名` 组织。可以在任务历史里点「查看」看到每个文件的完整路径。

---

## 命令行进阶

图形界面用的是 yt-dlp 进程内 API。需要更多控制时可直接用命令行：

```bash
# 激活环境
venv\Scripts\activate

# 下载单个视频，最高画质
yt-dlp "https://www.youtube.com/watch?v=xxxx"

# 批量下载（链接写在 urls.txt，一行一个）
yt-dlp -a urls.txt

# 限 720P，指定输出目录
yt-dlp -f "bv*[height<=720]+ba/b" -o "./downloads/%(title)s.%(ext)s" "链接"

# 从浏览器读 Cookie 下载会员内容
yt-dlp --cookies-from-browser chrome "链接"

# 只下载音频并转 mp3
yt-dlp -x --audio-format mp3 "链接"
```

---

## 常见问题

**Q：提示 "ffmpeg is not installed"？**
A：安装 FFmpeg 并确保在 PATH 中（`winget install Gyan.FFmpeg`）。程序会自动探测其目录。仅下载「最佳单文件」时不需要 FFmpeg。

**Q：YouTube 下载报签名解密错误？**
A：yt-dlp 更新频繁，先升级：`pip install -U yt-dlp yt-dlp-ejs`。本项目已集成 ejs 解密插件。

**Q：B站 1080P 下载失败？**
A：B站高画质需要登录。用 `browser:chrome` 方式配置 Cookie（先关闭浏览器），或导出 cookies.txt。

**Q：提示 "Requested format is not available"？**
A：选的格式该视频没有。改用「最佳单文件」或「仅音频」，或点「仅解析信息」看看实际有哪些格式。

**Q：批量下载中途某个失败会全部中断吗？**
A：不会，yt-dlp 会跳过失败项继续下一个，日志里能看到每条的结果。

---

← [返回 README](../README.md) · 上一篇：[抖音搬家](01-douyin.md) · 下一篇：[视频去重](03-process.md)
