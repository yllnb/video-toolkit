# 贡献指南

感谢你愿意改进这个项目！这里说明如何提交 Issue 和 Pull Request。

---

## 在开始之前

本项目是一个本地视频工具集，基于 yt-dlp、f2、DrissionPage、FFmpeg 等开源项目构建。我们欢迎：

- 🐛 Bug 反馈与修复
- ✨ 新功能（新平台支持、新的处理选项等）
- 📝 文档改进与翻译
- 🎨 界面优化

**不接受的贡献**：
- 任何形式的付费授权、订阅、时间锁代码
- 规避平台风控的自动化发布（本项目刻意保留手动确认）
- 侵犯版权或违反平台条款的功能

---

## 开发环境准备

```bash
# 1. Fork 仓库到自己账号，然后克隆
git clone https://github.com/你的用户名/video-toolkit.git
cd video-toolkit

# 2. 创建虚拟环境
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # macOS/Linux

# 3. 安装依赖（含开发依赖）
pip install -r requirements.txt
pip install pytest           # 测试用

# 4. 启动验证
python app/server.py
# 浏览器打开 http://127.0.0.1:8765/
```

---

## 项目结构

```
app/
├── server.py            # Flask 后端，所有 API 在这里
│   ├── /api/douyin      # 抖音下载
│   ├── /api/download    # 多平台下载
│   ├── /api/probe       # 链接解析
│   ├── /api/process     # 视频处理
│   ├── /api/publish     # 发布页面
│   └── /api/task/<id>   # 任务状态与日志流
├── launcher.pyw         # 无窗口启动器
├── publish_worker.py    # 发布辅助（备用）
└── static/index.html    # 前端单页界面
docs/                    # 文档与演示素材
```

**技术要点**：
- 后端用线程 + queue 实现任务日志实时推送（SSE）
- 下载类功能在**进程内调用** yt_dlp 的 Python API（不用 subprocess，避免子进程被环境限制）
- ffmpeg 处理用 subprocess（独立 exe，正常）
- Cookie 支持三种形式：文件路径、`browser:chrome`、文本

---

## 提交 Issue

提交前请先搜索现有 Issue，避免重复。好的 Issue 应包含：

- **问题描述**：清晰说明发生了什么
- **复现步骤**：1、2、3 ...
- **预期行为** vs **实际行为**
- **环境**：操作系统、Python 版本、浏览器
- **日志**：贴出界面控制台或 `logs/server.log` 的相关片段

⚠️ 提交日志时**务必打码 Cookie、token、账号信息**。

---

## 提交 Pull Request

### 流程

1. 从 `main` 分支创建新分支：`git checkout -b feature/你的功能名`
2. 修改代码，保持风格一致
3. 本地验证功能正常
4. 提交：`git commit -m "feat: 简明描述"`（见下方提交规范）
5. Push 到你的 Fork：`git push origin feature/你的功能名`
6. 在 GitHub 上创建 Pull Request

### 提交信息规范

采用约定式提交（Conventional Commits）：

| 前缀 | 用途 | 示例 |
|---|---|---|
| `feat:` | 新功能 | `feat: 支持 wget2 下载器` |
| `fix:` | Bug 修复 | `fix: 修复 Cookie 文本无法识别` |
| `docs:` | 文档 | `docs: 补充抖音模式说明` |
| `style:` | 界面样式 | `style: 优化移动端布局` |
| `refactor:` | 重构 | `refactor: 提取 Cookie 解析函数` |

### 常见贡献方向

**增加新平台**：
1. 大多数平台 yt-dlp 原生支持，只需在前端 `docs` 说明里补充
2. 特殊平台需在 `server.py` 增加对应 API 分支

**增加视频处理选项**：
1. 在 `api_process()` 里添加 FFmpeg 滤镜参数
2. 在 `static/index.html` 添加对应勾选框
3. 更新 `docs/03-process.md`

**增加发布平台**：
1. 在 `server.py` 的 `PLAT` 字典加映射
2. 在 `static/index.html` 发布区域加勾选框
3. 更新 `docs/04-publish.md`

---

## 代码规范

- Python 代码遵循 PEP 8，中文注释用 UTF-8
- 前端用原生 HTML/CSS/JS，不引入框架（保持轻量）
- 新增 API 要有错误处理和日志输出
- 涉及用户数据的功能要确保数据只存本地

---

## 行为准则

- 尊重他人，友善交流
- 不发布任何违法、侵权、有害的内容
- 不收集或上传用户数据

---

## 免责声明

贡献者同意其贡献内容以 MIT 协议开源。提交代码即表示你确认有权贡献该代码。

有问题欢迎开 Issue 讨论。Happy coding! 🎉
