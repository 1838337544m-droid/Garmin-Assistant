# Garmin Assistant | 佳明助手

### 0.3.17 — 一次下载，打开本机 API 设置窗口

**Windows 新用户：**下载[一键安装文件 Garmin-Assistant-0.3.17-Install.cmd](https://github.com/1838337544m-droid/Garmin-Assistant/releases/download/v0.3.17/Garmin-Assistant-0.3.17-Install.cmd)，双击运行。它会下载并校验正式安装包；若电脑缺少 Python，会询问是否安装；完成后自动打开本机设置窗口。点击“打开 Garmin 密钥页面”，再将**自己的** Personal API key 填进窗口中的隐藏输入框。密钥不要发到聊天里。安装过程需要网络，Windows 或单位安全策略可能要求确认或阻止脚本。遇到问题见[简易安装与排错](docs/EASY_INSTALL.md#中文版本)。

**只把 GitHub 链接发给普通网页 AI，不会在另一台电脑安装程序。**若使用能操作该电脑的本地 AI，请复制[完整安装指令](docs/INSTALL_WITH_AI.md#中文版本)，由它在那台电脑执行；否则请使用上面的单文件下载。

### 多页训练工作台与两次跑步对比

GitHub Releases 的 Windows 安装包现在包含 [`local-mcp/`](local-mcp/) 的 90 天多页工作台。安装后从开始菜单打开 **Garmin Assistant Daily**，或在已连接的 MCP 对话中说“打开训练日报”；两种入口均启动同一多页页面。首次进入“个人档案”可选择多个长期主项，分别保存目标和赛事，然后在“训练决策”选本次运动。打开页面不会自动同步或生成分析。每位用户使用自己的 Garmin Personal API 密钥，数据保存在本机。

新版工作台组件按 [PolyForm Strict 1.0.0](local-mcp/LICENSE) 授权，允许个人及其他非商业使用；其余 API 包组件按各自许可。安装包内含相应许可文本。

### 打开训练日报

安装 Windows 包后，从开始菜单点击 **Garmin Assistant Daily**；设置窗口中的“打开训练日报”、MCP 工具 `garmin_open_training_dashboard` 和命令 `garmin-assistant dashboard` 都打开同一套多页训练工作台。首次使用时，在“个人档案”勾选长期运动、分别设置目标和赛事；随后到“训练决策”选择本次运动。页面打开只读取本机结果，同步与分析需由用户点击触发。

工作台包含今日、运动、身体素质、训练决策、个人档案、营养与能量六页。运行时使用已安装版本的本机 Garmin 设置；不同用户不会共用密钥或健康数据库。跑步等专项指标在缺少个人区间时会显示待设置，不把比赛目标配速当作日常训练强度。

从 v0.3.2 起，在“运动 → 跑步专项记录”可选择两次跑步并填写可选的课后整堂课用力评分。双栏对比区分 Garmin 数值与用户填写内容；它只解释记录，不自动修改训练建议。

The Windows Start-menu entry, setup button, MCP dashboard tool and `garmin-assistant dashboard` command open the same installed multi-page workspace. Opening the page does not sync data or generate a report.

From v0.3.2, Sports → Running lets you compare two recorded runs and optionally save each whole-session effort rating. Device values and self-reports are labeled separately; the comparison does not change training advice.

### New 90-day workspace / 新版 90 天工作台

The multi-page training workspace, source and tests are published in
[`local-mcp/`](local-mcp/). Follow the [Windows/Codex installation guide](local-mcp/README.md#从-github-安装到自己的-windows--codex).
Each user needs their own Garmin Personal API key. This edition is licensed for
personal and other noncommercial use under [PolyForm Strict 1.0.0](local-mcp/LICENSE);
commercial use, modifications and redistribution are not permitted by that license.
The Windows installer in Releases includes the multi-page workspace from version 0.3.0.

新版多页训练工作台、完整源码和测试已公开在 [`local-mcp/`](local-mcp/)。
按[Windows/Codex 安装说明](local-mcp/README.md#从-github-安装到自己的-windows--codex)在本机安装；每位使用者需要自己的 Garmin Personal API 密钥。
本目录按 [PolyForm Strict 1.0.0](local-mcp/LICENSE) 授权，可供个人及其他非商业用途安装运行；该许可不允许商业使用、修改或再发布。
Releases 页面中的 0.3.0 及后续 Windows 安装包包含这套多页工作台。

[English version](#english-version) | [中文版本](#中文版本)

## English version

### Start here — no coding needed

**[Download one-file Windows installer](https://github.com/1838337544m-droid/Garmin-Assistant/releases/download/v0.3.17/Garmin-Assistant-0.3.17-Install.cmd)** ·
**[Install with a local AI agent](docs/INSTALL_WITH_AI.md#english-version)** ·
**[Step-by-step setup](docs/EASY_INSTALL.md#english-version)**

Download the release's **Garmin-Assistant-0.3.17-Install.cmd** and double-click it. It downloads and checks the matching installer, then opens the local API setup window. With a local AI agent that can execute on this computer, copy the full installation prompt. Pasting only the repository URL into an ordinary web chat cannot install software on another device.
The local setup window lets you choose English/中文, enter your key privately and select a client.
For DeepSeek Flash or V4 Pro, choose **DeepSeek API** in setup and open **Garmin Assistant DeepSeek**. [DeepSeek setup](docs/CLIENTS.md#deepseek-api)
Internet is required. Ordinary web chats cannot install local software by receiving a prompt.

Use your own Garmin Personal API key to sync activity and health data locally,
then ask an AI for running and recovery guidance with research citations and classic training frameworks.

**No Garmin password. No shared accounts. No maintainer health data included.**
This independent project is not affiliated with or endorsed by Garmin.

[Installation and user guide](docs/USER_GUIDE.md) · [Doubao / GPT / Claude setup](docs/CLIENTS.md) ·
[Updates and releases](docs/MAINTENANCE.md) · [References and verification](docs/REFERENCES.md) · [Changelog](CHANGELOG.md)

### First use

On first key setup or first interaction with the MCP, the assistant asks you to choose a language:

> Welcome to Garmin Assistant! / 欢迎首次使用佳明助手！
>
> Please choose your language / 请选择语言：
> **1. 中文　2. English**

The choice is saved. Before selection, 1/2 selects a language; afterwards numbers select functions.
Core menus, AI reply instructions and next-day reports support the selected language.
Switch any time with `garmin-assistant language en` or `garmin-assistant language zh`.
MCP cannot independently open a chat popup: the client presents the welcome at first interaction.

### Quick installation — Windows PowerShell

Install Python 3.12+ and Git. Open PowerShell and run **one line at a time**:

```powershell
git clone https://github.com/1838337544m-droid/Garmin-Assistant.git garmin-assistant-api
cd garmin-assistant-api
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\garmin-assistant.exe init --timezone America/New_York
```

Set your own IANA timezone rather than copying the example blindly. Default is UTC.
In setup, choose swimming, cycling or running, then enter your target distance and time. From the
CLI, use `init --sport swimming --goal-km 1.5 --goal-minutes 30` to save a 1,500 m swim goal.
For complete Windows and macOS/Linux instructions, see the [beginner user guide](docs/USER_GUIDE.md).

Run authentication **separately**:

```powershell
.\.venv\Scripts\garmin-assistant.exe auth
```

At `Garmin Personal API key (hidden):`, paste your complete personal key once into
**PowerShell**, then press **Enter**. **No characters or asterisks appear; that is normal.**
Do not paste your key into an AI chat. First use then asks for 1 (Chinese) or 2 (English).
`"saved": true` means the key was stored, not yet verified. Only after that, run:

```powershell
.\.venv\Scripts\garmin-assistant.exe doctor --live
```

`"garmin_status": "ok"` confirms a successful Garmin read. Never paste the authentication
and diagnostic commands together while the program is asking for the key.

### Function menu

| ID | Core function |
|---|---|
| 1 | Sync data and fill the interval since the previous successful sync |
| 2 | Review 30-day training frequency and performance trends, plus 90-day HRV, resting heart rate, sleep and SpO₂ |
| 3 | Review fatigue and recovery using personal trends, reported fatigue and soreness, and recent training volume |
| 4 | Plan tomorrow's swimming, cycling or running around your selected target distance and time |

Say **Show original function menu** or **显示原有功能菜单** to display the previous seven commands.
Custom prompt workflows retain IDs starting at **100**.
They cannot override core tools and do not execute arbitrary third-party code.

### AI client compatibility

| Client | Connection offered by this edition |
|---|---|
| Claude Desktop / Claude Code | Local stdio MCP configuration |
| GPT / Codex environments with local execution | Register the generated absolute command as a local MCP |
| Ordinary ChatGPT web/mobile | Generate a report locally and upload it; no remote OAuth connector is provided |
| Doubao editions that expose local MCP | Configure stdio through that edition's supported entry point |
| Ordinary Doubao chat / clients without local MCP | Upload a locally generated report; no automatic local sync |

Use `client-config` to generate paths for your actual installation. See the [client guide](docs/CLIENTS.md).
This release is not a hosted service, browser extension or prelisted official client application.

### Data and evidence

- Initial sync requests 93 days; later syncs fill gaps and revisit overlapping dates. Missing records and failures are explicit.
- Next-day assessment syncs first. Research is refreshed after 7 days since the last successful search, or on demand.
- HRV, sleep, resting heart rate and recent running are interpreted against personal references. Unknown symptoms remain unknown.
- Reports cite classic fitness–fatigue, intensity-distribution and Daniels frameworks alongside applicable recent research.
- Newly retrieved papers require appraisal; they do not automatically rewrite training rules.
- Advice is provisional until the morning recheck, not medical clearance, an injury-risk probability or a fastest-progress guarantee.

Keys, settings, history, reports and custom menus are outside the source checkout, so code updates preserve them.
Tool results go to your connected AI provider; choose a client that fits your privacy preferences.

### Updates, extensions and self-check

Releases are published periodically. Users choose when to update; the project does not silently download and execute new code.
See [maintenance and rollback](docs/MAINTENANCE.md). MIT covers the API core; the bundled workspace has separate PolyForm Strict terms. For the MIT-covered code, modification and forks are allowed;
the immutable core is an official-release/extension compatibility contract, not a prohibition on editing open-source code.

```sh
python -m pip install -e ".[dev]"
python -m pytest -q
python scripts/check_release.py
python -m build
```

CI runs synthetic tests on Windows, macOS and Linux without personal Garmin credentials.
See [verification scope](docs/REFERENCES.md) and [self-check records](docs/SELF_CHECK.md).

---

## 中文版本

### 从这里开始：不需要懂代码

**[下载 Windows 单文件安装器](https://github.com/1838337544m-droid/Garmin-Assistant/releases/download/v0.3.17/Garmin-Assistant-0.3.17-Install.cmd)** ·
**[交给本机 AI 安装](docs/INSTALL_WITH_AI.md#中文版本)** ·
**[一步步安装说明](docs/EASY_INSTALL.md#中文版本)**

下载 **Garmin-Assistant-0.3.17-Install.cmd** 并双击，安装完成后会弹出本地设置窗口，让你选择中文／English、私密输入密钥并选择客户端。能够操作**这台电脑**的本机 AI 也可按完整安装指令执行；普通网页 AI 收到仓库链接只会给出提示。
使用 DeepSeek Flash 或 V4 Pro 时，在设置中选 **DeepSeek API**，然后打开 **Garmin Assistant DeepSeek**。[DeepSeek 接入说明](docs/CLIENTS.md#deepseek-api-接入)
安装需要联网；普通网页聊天不能只凭收到一段指令就在电脑上安装软件。

用自己的 Garmin Personal API 密钥，在本机同步运动与健康数据，让 AI 结合
长跑训练、恢复研究和经典模型提供有出处的建议。

**不需要 Garmin 密码；不托管他人账号；不附带维护者的个人数据。**
本项目独立开发，不隶属 Garmin。

[安装与用户手册](docs/USER_GUIDE.md) · [豆包/GPT/Claude 接入](docs/CLIENTS.md) ·
[更新与发布](docs/MAINTENANCE.md) · [参考与验证范围](docs/REFERENCES.md) · [更新记录](CHANGELOG.md)

[英文快速入门](docs/ENGLISH_QUICKSTART.md)

## 首次使用 / First use

首次保存密钥或在 AI 中首次调用本助手时，会看到：

```text
欢迎首次使用佳明助手！
Welcome to Garmin Assistant!

请选择语言 / Please choose your language:
1. 中文
2. English
```

选择后会保存语言偏好，后续使用相应语言的核心菜单、AI 回复和明日建议报告。
语言选择完成前，“1/2”表示语言；完成后才按功能菜单编号操作。
随时说“切换为英文 / Switch to English”，或执行 `garmin-assistant language en`。
切回中文用 `garmin-assistant language zh`。核心编号和用户扩展不会改变。
MCP 无法自行向聊天窗口推送消息；客户端按连接指令在首次交互中展示欢迎语。

## 快速安装

需要 Python 3.12+ 和 Git。在 PowerShell 中：

```powershell
git clone https://github.com/1838337544m-droid/Garmin-Assistant.git garmin-assistant-api
cd garmin-assistant-api
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\garmin-assistant.exe init --timezone Asia/Shanghai
```

接下来**单独运行**：

```powershell
.\.venv\Scripts\garmin-assistant.exe auth
```

看到 `Garmin Personal API key (hidden):` 后，在 **PowerShell 窗口**
按 **Ctrl+V** 粘贴你自己的整串个人密钥，再按 **回车**。
**输入不会显示字符或星号，这是正常现象；只粘贴一次。**
首次运行会接着显示双语欢迎语；输入 `1` 选中文或 `2` 选 English，再按回车。
看到 `"saved": true` 只是保存成功，再单独运行连接检查：

```powershell
.\.venv\Scripts\garmin-assistant.exe doctor --live
```

检查结果中 `"garmin_status": "ok"` 表示已成功读取 Garmin。不要把密钥
粘贴到 AI 聊天中，也不要把 `auth` 和检查命令一起粘贴。
不熟悉命令行请按[零基础分步说明](docs/USER_GUIDE.md#第四步输入个人密钥最容易误解的一步)操作。

初始设置先选游泳、自行车或跑步，再填写距离和时间。命令行可用
`init --sport swimming --goal-km 1.5 --goal-minutes 30` 保存 1500 米游泳目标。
请配置自己的时区（默认 UTC）。
macOS/Linux 对应命令与说明见[用户手册](docs/USER_GUIDE.md)。

## 功能菜单

| 编号 | 核心功能 |
|---|---|
| 1 | 同步数据、补齐询问间隔 |
| 2 | 截至目前训练效果与状态。近 30 天运动频次和主要数据，近 90 天 HRV、静息心率、睡眠和血氧 |
| 3 | 疲劳与恢复。结合个人趋势、主观疲劳和酸痛、近期训练量，附研究出处 |
| 4 | 明天运动建议。选择游泳、自行车或跑步，再填写目标距离与时间 |

输入 **显示原有功能菜单** 可调出原来的七项功能。自定义功能仍保留。
自定义工作流从 **100** 起编号，不自动执行第三方代码。

## 平台接入

| 平台 | 本版接入方式 |
|---|---|
| Claude Desktop / Claude Code | 本地 stdio MCP 配置；桌面版也可按客户端支持的扩展机制自行封装 |
| GPT / Codex，支持本地 MCP 的桌面环境 | 用生成的绝对命令添加本地 MCP |
| 普通 ChatGPT 网页/手机聊天 | 本地生成报告后上传；本版不提供远程 OAuth 连接器 |
| 豆包工作等具有本地 MCP 入口的版本 | 按该版本入口配置 stdio；不能推断所有豆包版本都支持 |
| 普通豆包聊天 / 无本地 MCP 的客户端 | 生成报告后上传分析，不能自动同步本机 |

通过 `client-config` 生成实际安装路径配置，见[平台手册](docs/CLIENTS.md)。
本版没有提供云端服务、浏览器插件或一键上架的官方应用。

## 数据和依据

- 初次同步默认 93 天，后续填补间隔并复查重叠日期；缺失及失败明确标识。
- 每次明日分析先同步；文献成功检索满 7 天再联网更新，也可手动立即更新。
- 结合个人 HRV、睡眠、静息心率及近期跑步负荷；不知道的症状不当作没有。
- 引用经典适能—疲劳、强度分配、Daniels 分类及近期适用研究。
- 新论文标为待评估；不会因出现新文章就自动改写训练规则。
- 明日结果是预建议，晨起应复评；不作医疗放行、伤病概率或最快达标保证。

配置、密钥、缓存、报告与自定义菜单均位于个人数据目录，更新源码不会
覆盖。工具结果会发送给所连接的 AI，请按自己的隐私偏好选择平台。

## 更新与扩展

维护者不定期发布版本；用户主动更新，不静默下载执行新代码。
固定编号、独立配置和数据目录用于保留用户偏好。
升级、回滚与发版步骤见[维护手册](docs/MAINTENANCE.md)。
API 核心的 MIT 许可允许修改和 fork；随包工作台另按 PolyForm Strict 授权。“核心不变”是官方发行版及扩展接口的
兼容约定，不是禁止别人修改源码。详见 [贡献说明](CONTRIBUTING.md)。

## 自检

```sh
python -m pip install -e ".[dev]"
python -m pytest -q
python scripts/check_release.py
python -m build
```

仓库 CI 在 Windows/macOS/Linux 运行合成测试，不使用真实 Garmin 密钥。
实际完成的测试范围和客户端限制见[参考与自检](docs/REFERENCES.md)。
