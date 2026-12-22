# Changelog | 更新记录
[English version](#english-version) | [中文版本](#中文版本)

## 0.3.17 — Unified training workspace

Shares the alpine glass design across six views and improves the home layout, charts and mobile navigation.

## 0.3.16 — Windows account persistence

Fixes saving the active dashboard account when Windows redirects local application files across volumes.

## 0.3.15 — Distinct alpine previews

Restores the individual preview layouts and adds mountain mist and press feedback. Reduced-motion preferences are respected.

## 0.3.10 — Sharp connection previews

Renders preview titles and charts directly in the browser and preserves the mountain artwork without lossy recompression.

## 0.3.9 — Alpine header and background

Restores the mountain mark, local connection label and preview badge. Softens the bottom landscape and improves text size.

## 0.3.8 — Connection page layout

Restores the continuous alpine backdrop, preview placement and centered controls from the approved design.

## 0.3.7 — Alpine connection workspace

Includes the approved offline alpine illustrations, sport preview cards and responsive browser connection form.

## 0.3.6 — Browser connection page

Open the local connection page after installation. Enter a Garmin key or use the saved connection, synchronize and open the training workspace. Switching keys starts a separate local dashboard history. Restart the MCP client after switching accounts.

安装后在浏览器输入密钥或沿用已有连接，同步后进入工作台。更换密钥会建立独立的本地记录。切换后重启 MCP 客户端以使用新连接。

## English version

### 0.3.5 — Windows installer compatibility

- Verify the archive and wheel with .NET SHA-256 even when Get-FileHash is unavailable. Includes all 0.3.4 changes.

### 0.3.4 — Calendar export and training interpretation

- Export races and conditional review reminders to ICS from Training Decision. Import manually, no calendar account required.
- Compare two saved runs from chat. Review session counts, zone coverage, training intensity distribution, race context, recovery and clearance limits.

### 0.3.3 — One-file Windows install entry

- Releases now provide one `Garmin-Assistant-0.3.3-Install.cmd` download. It verifies a version-pinned bootstrap and installer ZIP, installs the local app, then opens the existing setup window for private API-key entry.
- The ZIP and manual paths remain available. The README now explains that pasting a repository URL into an ordinary web chat cannot install on another device.

### 0.3.2 — Two-run effort comparison

- In the running sport detail, select two recorded runs and optionally save a 0–10 whole-session effort rating for each. A side-by-side view separates Garmin distance and pace from athlete-entered effort, discloses missing data and incomplete sync, and offers one next recording action.
- Ratings stay in local workspace preferences and older entries outside the 90-day activity window are dropped on the next comparison save. This explanation does not change training decisions or doses.

### 0.3.1 — Installer verification fix

- Headless Windows CI can skip Start-menu shortcut creation while still installing and testing the multi-page workspace. Normal interactive installs keep the shortcut.

### 0.3.0 — Multi-page workspace in the installer

- The Windows installer and `garmin-assistant dashboard` now launch the 90-day, six-page local workspace. The MCP dashboard tool and setup button use that same entry.
- Personal profile supports multiple long-term sports, each with a separate goal and event. Training decisions use the selected sport's saved information.
- The `garmin_local` workspace component carries its PolyForm Strict 1.0.0 license in the package; other components retain their own licenses.

### 0.2.4 — Evidence-linked goal guidance

- Compare a saved goal with recent sport-specific ability and show the evidence, uncertainty, and goal gap. When the target appears beyond current evidence, flag the load concern and offer a conservative seven-day consolidation option before any optional goal change.
- Explain recommendations with classic training frameworks and recent research, including dates, applicability, and limitations. Alternative goals are suggestions and are never saved automatically.

### 0.2.3 — Sport targets and race-aware guidance

- Save sport-specific targets with the correct units and use only target ranges the athlete entered or confirmed.
- Capture event sport, date, distance, elevation, priority, and goal time as planning context; derive arithmetic target pace without presenting it as a performance prediction or changing training zones automatically.

### 0.2.1 — Interpreting training and recovery

- Training reports compare recorded aerobic and anaerobic stimulus, VO₂max estimates, and speed at similar heart rate and duration. They also summarize recorded strength volume and activity energy expenditure.
- Recovery reports apply an adapted HRV decision rule and combine it with resting heart rate, sleep, perceived fatigue and soreness to explain the next-session recommendation.

### 0.2.0 — Multisport training and recovery

- Added the four-item primary menu, 30-day training and 90-day health reports, and personal recovery reports with citations and missing-data coverage.
- Added a next-day plan for swimming, cycling and running with user-selected distance and time. The original seven-command menu and previous tool interfaces remain available.
- Setup saves the selected goal sport, distance and time. Tomorrow's plan can reuse it or accept a one-off goal.

### 0.1.8 — Windows redirected settings files

- Retry atomic settings and Claude configuration saves using resolved file paths when Windows Store Python reports a cross-volume rename for redirected files.

### 0.1.7 — Setup access diagnostics

- Setup identifies the affected data or client configuration file and distinguishes access denial from a file in use. On Windows, it reports the process integrity level when available and explains how to reopen setup under the normal user account.
- The bilingual AI installation instructions explain how to hand off setup when the AI cannot write to user files. [Issue #1](https://github.com/1838337544m-droid/Garmin-Assistant/issues/1)

### 0.1.6 — Setup diagnostics

- Saving the same client connection twice succeeds. Switching an existing connection to a different installation still asks for explicit replacement and creates a backup.
- **Save and check Garmin** verifies the credentials independently of AI client registration. Setup reports which step failed and keeps the key field available for correction if settings could not be saved.

### 0.1.5 — DeepSeek chat

- Added local chat with DeepSeek Flash and V4 Pro using the existing Garmin tools.
- Added the DeepSeek setup choice and Windows Start-menu shortcut. The chat uses a separate DeepSeek API key and asks before sending questions and tool results to DeepSeek.

### 0.1.4 — Guided local installation

- Added English/Chinese AI installation prompts and two README entry points.
- Added a Windows release ZIP: double-click launcher, Python/Tk detection, optional per-user WinGet install and versioned venv.
- Added a local setup wizard for language, masked API key, timezone and running goal.
- Added backup-preserving Claude configuration and Codex CLI registration; Doubao remains conditional config export.
- Added a separate live Garmin check, Start-menu setup shortcut and installer CI smoke checks.
- Core menu and training/data behavior are unchanged. The unsigned script installer is not an official store extension.

### 0.1.3 — 2026-10-31

- Reorganized public documentation into English-first and Chinese-second sections.
- Added **English version | 中文版本** navigation directly beneath the README title and document titles.
- Translated installation, client setup, updates, references, security, contribution and self-check guidance.
- Updated release presentation to bilingual titles; runtime behavior and core functions are unchanged.

### 0.1.2 — 2026-10-31

- Added a bilingual first-use welcome with explicit Chinese/English selection and persistent preference.
- Added welcome/language CLI commands and MCP tools; health reads wait until a language is selected.
- Localized core menus, AI reply instructions and next-day reports; raw Garmin fields/custom text remain unchanged.
- Preserved core IDs, reserved English core names and urgent-symptom priority; added an English quickstart.
- Documented that MCP prompts on first interaction rather than independently pushing chat messages.

### 0.1.1 — 2026-10-31

- Clarified beginner installation, hidden key entry, key storage versus connection checks, and failure handling.
- Separated authentication and diagnostics to prevent the next command being pasted as a key.
- Updated the homepage and macOS/Linux guidance.

### 0.1.0 — 2026-10-31

- First public release using the official Garmin Personal API/client.
- Added local history sync, next-day advice, weekly research discovery and classic-framework citations.
- Added configurable timezone/goals, stable hideable core IDs 1–7, and independent custom IDs >=100.
- Stored personal state separately from code; documented Windows/macOS/Linux installation and client/report-upload routes.

---

## 中文版本

### 0.3.5 — Windows 安装兼容性

- 通过 .NET 校验安装包和程序文件的 SHA-256，兼容缺少 Get-FileHash 的环境。包含 0.3.4 全部功能。

### 0.3.4 — 外部日历与训练解读

- 在训练决策中选择已保存赛事的项目，导出赛事 ICS。生成有七日安排的跑步报告后可导出复评提醒。手动导入日历，重新导入前请清理旧提醒。
- 聊天输入“对比两次长跑”，从近 90 天记录中指定两次。工作台展示距离、时长、配速与整堂课自评。
- 区分资料不足与恢复不足，修正未统计次数，新增 80/20 双口径试算、赛前减量与巩固区别、深睡、距离、谈话强度和伤后许可范围说明。更新后请重新生成分析。

### 0.3.3 — Windows 单文件安装入口

- Release 新增 `Garmin-Assistant-0.3.3-Install.cmd`：下载并校验同版本启动脚本与安装包，安装后打开本机 API 密钥设置窗口。
- 保留 ZIP 与手动安装方式；首页说明普通网页聊天收到仓库链接后无法在另一台设备自动安装。

### 0.3.2 — 两次跑步用力感受对比

- 在“运动 → 跑步专项记录”选择两次跑步，可分别保存 0–10 的整堂课用力自评。双栏界面区分 Garmin 距离、配速与用户填写的自评，标明缺项和同步局限，并提示下次课后记录。
- 自评只保存在本机；下次保存对比时清理 90 天窗口外的旧项。解释不会改动训练判定或剂量。

### 0.3.1 — 修复安装验收

- 无界面 Windows CI 可跳过开始菜单快捷方式创建，继续完成多页工作台安装与验证；普通交互安装仍创建快捷方式。

### 0.3.0 — 安装包内置多页工作台

- Windows 安装包与 `garmin-assistant dashboard` 默认打开 90 天六页本机工作台；MCP 打开日报工具和设置窗口按钮使用同一入口。
- 个人档案可保存多个长期主项，各自设置目标和赛事；训练决策读取所选运动对应资料。
- 工作台组件的 PolyForm Strict 1.0.0 许可随包发布；其他组件沿用各自许可。

### 0.2.4 — 有依据的目标指导

- 将已保存目标与近期专项能力对照，展示判断依据、不确定性和目标差距。若目标超出现有证据支持的范围，标出负荷顾虑，并先提供保守的 7 天巩固选项；只有用户选择后才调整目标。
- 建议附经典训练框架与近期研究，并注明日期、适用对象和局限。备选目标仅供参考，不会自动保存。

### 0.2.3 — 分项目目标与赛事指导

- 按运动项目保存目标及对应单位，只使用运动者填写或确认过的目标范围。
- 将赛事项目、日期、距离、爬升、优先级和目标用时作为规划背景；可换算目标配速，但不将其冒充成绩预测，也不自动改变训练区间。

### 0.2.1 — 训练成效解读与恢复建议

- 训练报告比较有氧与无氧刺激、VO₂max 估计和相近心率与时长下的速度，同时汇总力量训练量与运动消耗。
- 恢复报告计算个人 HRV 下界，结合静息心率、睡眠、自评疲劳和酸痛，解释下一次训练的调整建议。

### 0.2.0 — 多项目训练与恢复

- 新增四项主菜单、30 天运动及 90 天身体状态报告，以及标明出处和缺测项的个人恢复报告。
- 明日建议支持游泳、自行车、跑步，由用户选择目标距离和时间。原七项菜单与原工具接口仍可用。
- 初始设置先选项目，再保存目标距离和时间。明日建议可以沿用已保存目标，也可以临时改选。

### 0.1.8 — Windows 重定向设置文件

- Windows 商店版 Python 报告跨卷重命名时，改用文件实际所在路径重试原子保存，修复本机设置和 Claude 配置的保存问题。

### 0.1.7 — 设置权限诊断

- 设置窗口指出受影响的数据或客户端配置文件，区分权限不足与文件占用。Windows 可读取时显示进程完整性级别，并说明如何用平常登录的账户重新打开设置。
- 中英文 AI 安装说明补充了受限环境下由用户自行完成设置的步骤。[Issue #1](https://github.com/1838337544m-droid/Garmin-Assistant/issues/1)

### 0.1.6 — 安装自检

- 重复保存同一客户端连接可以正常完成。切换到另一个安装时，仍需明确勾选替换，并先备份原配置。
- **保存并检查 Garmin** 可独立验证凭据。设置窗口分别报告本机设置、实时读取和客户端注册结果，保存失败时保留密钥输入以便修正。

### 0.1.5 — DeepSeek 聊天

- 新增 DeepSeek Flash 和 V4 Pro 本地聊天入口，复用现有佳明工具。
- 设置窗口新增 DeepSeek 选项，Windows 新增开始菜单快捷方式。聊天使用独立的 DeepSeek API 密钥，发送问题和工具结果前会询问用户。

### 0.1.4 — 本地引导安装

- 新增中英双语 AI 安装指令和 README 两个安装入口。
- 新增 Windows 发布 ZIP：双击启动、检查 Python/Tk、可选为当前用户通过 WinGet 安装 Python，使用独立版本环境。
- 新增本地设置窗口：语言、隐藏密钥输入、时区和跑步目标。
- Claude 配置合并和 Codex CLI 接入前备份；豆包仍为取决于客户端支持情况的配置导出。
- 新增独立 Garmin 连接检查、开始菜单设置快捷方式和安装器 CI 冒烟检查。
- 核心菜单及训练／数据逻辑不变。安装包是未签名脚本，不是平台官方商店扩展。

## 0.1.3 — 2026-10-31

- GitHub 首页和公开文档统一为英文在上、中文在下。
- README 标题下第一行增加 English version | 中文版本 跳转，中文入口使用中文。
- 安装、平台接入、更新、参考、安全、贡献和自检说明补充英文内容。
- 发布标题改为双语；程序行为和核心功能保持不变。

## 0.1.2 — 2026-10-31

- 首次使用显示中英双语欢迎语，请用户选择 1. 中文 / 2. English，不自动代选。
- 保存语言偏好；新增 welcome/language 命令及 MCP 欢迎、切换语言工具。
- 选择语言前不读取健康数据；MCP 在首次交互中展示，不能独立向聊天窗口推送消息。
- 核心菜单、AI 回复语言指令和明日建议报告支持英文；原始 Garmin 字段与用户工作流不改写。
- 保留核心 1–7，阻止英文核心名称被扩展覆盖，英文建议保留紧急症状优先级。
- 补充英文快速入门和首次语言选择说明。

## 0.1.1 — 2026-10-31

- 补充零基础安装步骤：打开 PowerShell、逐行执行、密钥获取、隐藏输入、
  保存与连接验证的区别、失败处理，并拆开认证和检查命令避免误粘贴。
- 首页及 macOS/Linux 安装说明同步补充密钥输入提示。

## 0.1.0 — 2026-10-31

- 首个公开版，使用 Garmin 官方 Personal API 和官方 Python 客户端。
- 本地同步、区间历史、明日跑步预建议、每七天文献更新和经典模型引用。
- 可配置时区与跑步目标；默认 UTC，10 公里/60 分钟。
- 核心菜单 1–7 可隐藏；“显示原有功能菜单”恢复，不删除自定义功能。
- 自定义提示词工作流采用 100 起的稳定编号，不能覆盖核心工具。
- 配置与用户数据独立于源码；支持 Windows/macOS/Linux 的安装流程。
- 提供 GPT/Codex、Claude、豆包接入说明以及无本地 MCP 时的报告导入方式。
# 0.2.2

- Add the local interactive training dashboard and Windows Start-menu shortcut.
- Bundle the multisport dashboard engine with its own license.
- Display analysis results directly in the browser with per-launch loopback authorization.

