# 01 · 抖音搬家

抖音视频/图集下载、去水印，支持单个作品、用户主页、点赞、收藏、合集、音乐等多种模式。

---

## 快速上手（3 步）

1. 打开工具界面，切到 **「抖音搬家」** 标签
2. 粘贴抖音分享文案或主页链接到输入框
3. 点 **「开始下载」**

首次使用下载公开作品**不需要 Cookie**，可以直接试。

---

## 支持的链接类型

| 链接类型 | 示例 | 说明 |
|---|---|---|
| 单个作品 | `https://www.douyin.com/video/xxxxx` | 直接下载该视频 |
| 分享短链 | `https://v.douyin.com/xxxxx/` | 粘贴完整分享文案也能自动识别 |
| 用户主页 | `https://www.douyin.com/user/xxxxx` | 批量下载该用户作品 |
| 合集 | `https://www.douyin.com/collection/xxxxx` | 下载整个合集 |

> 💡 从抖音 App 点「分享 → 复制链接」，把整段文案粘进来即可，程序会自动提取链接。

---

## 参数详解

### 下载模式

界面上的模式芯片对应不同的下载范围：

| 模式 | 说明 | 需要 Cookie |
|---|---|---|
| **主页作品** `post` | 下载用户发布的所有作品 | 否（公开内容） |
| **单个作品** `one` | 只下载一条视频 | 否 |
| **点赞作品** `like` | 下载用户点赞列表 | ✅ 是 |
| **收藏作品** `collection` | 下载用户收藏列表 | ✅ 是 |
| **合集** `mix` | 下载指定合集 | 否（公开合集） |
| **音乐** `music` | 下载原声音乐 | 否 |

### 保存目录
留空则保存到项目根目录的 `downloads/`。文件按 `下载目录/作者名/视频标题.扩展名` 组织。

### 最大下载数
`0` 表示全部下载；填数字（如 `20`）只下载最新的 N 个。

### 附加选项
- **保存原声**：单独保存视频背景音乐文件
- **保存封面**：保存视频封面图
- **保存文案**：把视频标题/描述保存为文本文件

---

## Cookie 配置

下载点赞、收藏、高画质内容需要先登录。三种方式（在 Cookie 输入框里填）：

### 方式一：浏览器自动读取（推荐，最简单）
```

browser:chrome
```
程序会从本机 Chrome 的登录态自动读取 Cookie。**使用前请先关闭 Chrome**。也支持 `browser:edge`、`browser:firefox`。

### 方式二：粘贴 Cookie 文本
从浏览器开发者工具（F12 → Network → 选中请求 → Headers → Cookie）复制完整 Cookie 字符串，粘贴到输入框。程序会自动转成合法的 Cookie 文件。

### 方式三：Cookie 文件路径
填一个已有的 Netscape 格式 `cookies.txt` 文件的完整路径。

> ⚠️ Cookie 含登录凭据，请妥善保管。程序只在本地使用，不会上传。

---

## 高级用法：f2 命令行批量

界面底层用的是 yt-dlp 的抖音内核。如果需要更强的批量能力（按日期区间、增量下载、图文/直播等），可以用项目附带的 f2：

```bash
# 先激活虚拟环境
venv\Scripts\activate

# 下载用户主页全部作品
python -m f2 dy -u "https://www.douyin.com/user/xxxx" -M post -p ./downloads

# 只看最近 30 天，最多 50 个，保存封面和文案
python -m f2 dy -u "主页链接" -M post -i "2026-11-01|2026-12-01" -o 50 -v true -d true

# 自动读取浏览器 Cookie（先关闭浏览器）
python -m f2 dy -u "主页链接" -M like --auto-cookie chrome

# 下载合集
python -m f2 dy -u "合集链接" -M mix -p ./downloads
```

f2 的完整模式：`one`（单个）、`post`（主页）、`like`（点赞）、`collection`（收藏）、`collects`（收藏夹）、`music`（音乐）、`mix`（合集）、`live`（直播）、`related`（相关推荐）。

查看全部参数：`python -m f2 dy --help`

---

## 常见问题

**Q：粘贴链接后提示「请填写抖音链接」？**
A：检查链接是否完整。短链 `v.douyin.com/xxx` 也可以，但必须以 `http` 开头。

**Q：下载失败，日志里有 "Sign in to confirm you're not a bot"？**
A：抖音触发了风控。配置 Cookie（方式一最简单）后重试，或稍后再试。

**Q：下载的视频没有声音？**
A：抖音部分作品本身就是图片或无声视频。若是正常视频无声，检查 qualities 设置或换用 f2 命令行。

**Q：能下载图文/直播吗？**
A：图形界面目前主打视频。图文和直播请用上面的 f2 命令行（`-M mix` / `-M live`）。

**Q：下载速度慢？**
A：抖音限速与账号、网络有关。挂 Cookie 登录态通常更快更稳。

---

← [返回 README](../README.md) · 下一篇：[多平台下载](02-download.md)
