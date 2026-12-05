# 本地 Garmin MCP

已接入 Garmin 官方 Personal API，通过 stdio 在本机运行。

## 版权与使用

本目录原创代码、文档与测试版权归 **1838337544m-droid © 2026** 所有，按
[PolyForm Strict 1.0.0](LICENSE) 授权。个人及其他非商业用途可自行下载、安装和运行；
不允许修改、再发布、托管、转售或商业使用。商业用途需先取得书面许可。
这不是 OSI 定义的开源许可证。API 版本根目录的 MIT 许可不适用于本目录。
版权范围和作者信息见 [COPYRIGHT.md](COPYRIGHT.md) 与 [AUTHORS.md](AUTHORS.md)。

第三方 Python 依赖不属于本项目，仍受其各自许可约束；发布包含依赖的安装包前，
请按 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) 核对所需声明。本项目独立开发，
不隶属或获得 Garmin 认可。

未经事先书面批准不接受外部贡献，规则见 [CONTRIBUTING.md](CONTRIBUTING.md)；对外分享前
使用 [RELEASE_CHECKLIST.md](RELEASE_CHECKLIST.md)，并在 [VERSION_HISTORY.md](VERSION_HISTORY.md)
保留版本与归档校验记录。

## 从 GitHub 安装到自己的 Windows / Codex

每位使用者都要在自己的电脑上安装，并提供自己从 Garmin Personal API 获得的密钥；
仓库不包含任何人的密钥或健康记录。以下示例将代码放在 `C:\GarminAssistant`，
可换成自己的路径，但请把 `API.txt` 放在代码目录的上一级。

1. 安装 Python 3.12，并下载本仓库到 `C:\GarminAssistant`：

   ```powershell
   git clone https://github.com/1838337544m-droid/Garmin-Assistant.git C:\GarminAssistant
   ```

   也可在 GitHub 页面选择 **Code → Download ZIP**，解压后把解压目录作为
   `C:\GarminAssistant`，确保其中有 `local-mcp\server.py`。

2. 在 PowerShell 安装本目录的依赖：

   ```powershell
   py -3.12 -m venv C:\GarminAssistant\local-mcp\.venv
   & C:\GarminAssistant\local-mcp\.venv\Scripts\python.exe -m pip install -r C:\GarminAssistant\local-mcp\requirements.lock.txt
   ```

3. 在 `C:\GarminAssistant\API.txt` 新建文本文件，只写入自己的 Garmin Personal API
   密钥。不要把密钥发给别人；仓库根目录的 `.gitignore` 已排除 `API.txt`。

4. 用 Codex CLI 注册本地服务：

   ```powershell
   codex mcp add garmin_local -- C:\GarminAssistant\local-mcp\.venv\Scripts\python.exe C:\GarminAssistant\local-mcp\server.py
   codex mcp list
   ```

   若已经有同名的 `garmin_local` 注册，先确认它是你要替换的旧入口，再运行
   `codex mcp remove garmin_local`，然后重新执行添加命令。此操作只移除 MCP 注册，不删代码或个人数据。

5. 完全退出并重启 Codex。在对话中说 **“打开训练日报”**；进入页面后点击
   **“同步近 90 天”**，再到“训练决策”生成分析。打开页面本身不会同步 Garmin，
   也不会自动生成新报告。

若通过 `git clone` 安装，更新时在 `C:\GarminAssistant` 运行 `git pull`，然后重启 Codex；
若通过 ZIP 安装，请重新下载最新 ZIP 并更新 `local-mcp` 文件，保留自己的 `API.txt`。
安装器发布页提供的是独立 API 版本，不是本目录的多页工作台。

## 怎么用

注册并重启 Codex 后，可以直接问：

- “用本地 Garmin 数据看看我今天的睡眠。”
- “查询最近 7 天的步数和压力变化。”
- “列出最近三次运动，查看最近一次的详情。”
- “刷新 Garmin，读取最新数据。”

你不需要手动启动 Python。Codex 会启动本地服务进程。
其他 AI 客户端需要单独添加相同的 stdio 命令，不会自动共享 Codex 配置。

程序：`<代码目录>/local-mcp/.venv/Scripts/python.exe`

参数：`<代码目录>/local-mcp/server.py`

## 同步行为

提问时按需读取 Garmin，查询结果保存在本机 SQLite。
同一查询在 15 分钟内复用缓存；`refresh=true` 强制更新。
查询失败时，有缓存则返回 `stale` 并带上原读取时间；无缓存则返回错误。
空结果表示没有可用数据，不能解释成零。日期默认按 Asia/Dubai 确定，
数据中的 Garmin 日历日期、时间戳和单位保持原样。

这里没有设置定时任务或后台通知，也不会自动下载整个账户的历史数据。
未查询的数据不会持续采集。较长时间的趋势通过范围查询和运动分页获取。
手表必须先同步到 Garmin Connect，本服务才能读到新数据。

## 文件位置

- 个人密钥：`<代码目录>/API.txt`（只放自己的密钥；不要提交到 Git）
- 缓存和访问令牌：`%LOCALAPPDATA%/GarminLocalMCP/`
- MCP 配置：`%USERPROFILE%/.codex/config.toml`
- 验证报告：本目录 `verification-report.json`（只有状态及大小，没有健康数值或密钥）

请将 `API.txt` 保存在只有自己可以读取的位置。密钥不会写入 MCP 配置或传给模型；
缓存位于当前 Windows 用户的本地应用数据目录。服务仅访问 Garmin 官方 Personal API 主机。
官方 SDK 自动更新访问令牌；个人密钥到期后需要在 Garmin 网站重新创建，
将新密钥替换到上级目录的 `API.txt`，然后让 AI 强制刷新。更新后建议重启 Codex。
若换成另一个 Garmin 账户，先退出 Codex，再移走本地缓存目录，避免使用旧账户缓存。

## 提供的工具

| 工具 | 用途 |
|---|---|
| garmin_status | 缓存覆盖和同步状态，不联网 |
| garmin_daily_summary | 指定日期的健康日汇总 |
| garmin_sleep | 睡眠和可用的分期数据 |
| garmin_heart_rate | 指定日期心率 |
| garmin_hrv | 指定日期心率变异性 |
| garmin_range | 步数、压力、Body Battery 范围查询 |
| garmin_activities | 运动记录列表，支持日期过滤和分页 |
| garmin_activity_detail | 指定运动详情 |

全部为只读工具。可用字段受 Garmin Personal API、设备和已同步记录限制。
没有实现训练准备度、写入训练计划或手表实时数据。

## 新增：同步与明日训练建议

新增三个工具（重启 Codex 后加载）：

| 工具 | 用途 |
|---|---|
| garmin_sync_data | 首次回填 93 天；之后重取最近 7 天重叠区间并同步新日期；full=true 完整重取 |
| garmin_assess_tomorrow | 自动同步、检查文献缓存，结合个人 HRV/睡眠/静息心率及跑步记录给出明日预建议 |
| garmin_update_research | 联网更新长跑训练、恢复及回跑康复论文候选资料 |

直接说“同步 Garmin 数据”“分析明天是否适合运动”“更新长跑训练和康复文献”即可。
训练目标已设为 **10 公里跑进 60 分钟**。日常轻松跑以谈话强度为准，
不要求每次都按目标比赛配速跑，也不承诺最快达标周数。

分析时可附上当前疼痛/疲劳评分、疾病、步行痛、局部骨痛、胸痛/晕厥情况
以及计划距离。未提供的项目保留“未知”，不会默认没有症状。
今晚睡眠未知，所以明日结果始终是预建议，明早同步后应复评。

数据历史保存在解析后的 `%LOCALAPPDATA%/GarminLocalMCP/history.sqlite3`。
Windows Store Python 可能将该目录映射到 WpSystem 下；程序会解析真实路径。
增量同步会保留更早的历史；成功更新区间按 Garmin 当前记录校正，
失败区间保留原数据并报告 partial。full=true 可校正更早日期的修改/删除。

中文报告及 JSON 保存到 `<代码目录>/reports/readiness_日期.md` 和同名 JSON。
报告目录含健康数据，已经限制为当前 Windows 用户和 SYSTEM 可访问。
迁移电脑时，历史数据库和个人报告都是可选项，API.txt 仍然需要妥善传输。

文献更新优先使用 PubMed API，失败时通过 EMBL-EBI Europe PMC 获取 PubMed
收录论文。只发送文献检索词，不发送健康数据。默认分析时至多每 7 天
重新检索一次，手动更新可立即检索。成功/失败时间与来源会记录在报告中。
预置 6 篇经过核验的 2024–2026 年文献作为解释依据；新检索论文属于
待评估候选，不会自动改写判断规则。该检索不是穷尽式系统综述。

无需额外 AI API 密钥；数值筛查与初步建议在本地执行，由聊天中的 AI
结合数据、引用和你的主观信息解释。规则是可解释的训练辅助，
不等同于医学放行、精确伤病预测或 Garmin 官方训练准备度。

也可以在本目录用命令行：

```powershell
.\.venv\Scripts\python.exe cli.py sync
.\.venv\Scripts\python.exe cli.py sync --days 93 --full
.\.venv\Scripts\python.exe cli.py tomorrow
.\.venv\Scripts\python.exe cli.py research
```

`tomorrow --no-sync --no-research` 可离线查看辅助报告，但会明确显示
数据未在本次确认更新，不据此批准质量训练。没有新增定时后台任务。

## 多运动能力处方（2026-11-20）

### 打开 90 天训练工作台

训练决策中的“长期项目目标”与本次计划参数分别展示。选择运动后，可直接编辑该项目的计划：跑步距离、分:秒/km 配速范围和可选心率；骑行时长、功率和速度；游泳距离、分组、休息及每100米配速；攀岩时长、VB/V0–V17 难度、路线数量和休息，也可填写其他难度体系。点击生成分析时保存参数，下次沿用。用户输入是待复核的计划，恢复筛查仍可降级或不安排剂量；等级体系之间不换算。

在 Codex 对话中说 **“打开训练日报”**，即可打开本机交互页面；也可在本仓库运行
`python cli.py dashboard`。页面打开只读取本机缓存，不会自动联网同步或生成处方。
顶部点击“同步近 90 天”后，工作台会显示 90 天运动、恢复趋势及每周图表。

首次使用按以下顺序操作：

1. 到“个人档案”勾选一个或多个长期主项，分别填写目标描述、目标日期和可选结构化指标；各项目的赛事计划也独立保存。身高、体重、体脂率与肌肉量保存在本机。BMI 和静息能量是标明公式的估值。
2. 到“运动”设置你真正有目标的项目。跑步/游泳配速使用 `5:30` 这样的分:秒格式；骑车填写功率或速度范围；攀岩填写熟悉等级、路线数和休息。项目目标和执行区间只需设置一次，之后可修改。
3. 若近期有赛事，到对应运动的档案卡片填写赛事日期、距离、爬升、目标时间和优先级；有真实比赛或计时测试时可另行记录成绩。训练决策只读取本次运动的长期目标与赛事。
4. 到“训练决策”选择已经保存目标的运动，沿用上次身体状态；状态变化时再改。点击“同步并生成训练分析”，结果会直接显示在页面里。没有目标的项目不能生成专项训练建议。

“运动”页按首次 90 天活动频率排序；可用上下按钮手动排序，修改后会保存在本机。
要比较两次跑步，在“运动”页打开“跑步专项记录”，展开“两次长跑对比”，选择两条记录；如有课后记录，分别填写整堂课用力 0–10，再点击“保存自评并比较”。距离和平均配速来自 Garmin，课后用力来自你的填写；缺少的值显示“未记录”。结果只解释数据与未知项，不调整训练处方，也不把今天的疲劳评分当成某次训练的课后评分。自评只保存在本机。
各专项只显示 Garmin 实际返回的指标。跑步经济性需氧耗测量；没有有效专项测试时不做成绩预测；没有饮食记录时不推算热量摄入。页面会标出缺项、模型边界及比赛目标和训练能力的区别。

日报服务只监听 `127.0.0.1` 随机端口并使用单次访问令牌；不要分享页面地址。结束时点击“关闭本次日报服务”，重新打开时再次说“打开训练日报”。

每次评估会同时生成离线 HTML 日报。多项目结果返回 `report_html` 路径；
旧跑步报告的同名 `.html` 文件也可直接用浏览器打开。页面包含能力总结、
数据缺项、研究来源和运动选择区。选择区生成可复制的 MCP 请求，
不会在浏览器中自行计算或保存新的处方。页面无需网络字体或外部脚本。

使用 `garmin_set_athlete_profile` 保存长期主项与目标，再调用 `garmin_assess_session`
选择明天的项目：running、cycling、swimming、climbing 或 other。配置写入本地，
Garmin 数据工具仍只读。游泳需提供 shoulder_pain=false 和 swimming_alone=false，
否则降级恢复。攀岩不能从 Garmin 推断指力、肌腱或皮肤准备度。

新报告包含行动、能力总结、依据、缺项与降级条件，每次保存为独立文件。
首期骑车、游泳和攀岩提供保守方向，不生成质量课或未经核验的配速、瓦数、等级、时长。
专项研究尚待核验；原跑步工具及旧报告格式保留。

## 每次分析的固定流程（2026-10-31）

1. 先补齐上次完整同步后至今的健康和运动数据，重查 7 天重叠区间；
   即使间隔超过默认 93 天，也尝试补齐整个间隔，分析仍使用近期 93 天。
   接口无法提供的记录或同步失败会明确报告，不保证 Garmin 保留所有历史。
2. 文献成功检索距本次满 7 天就重新检索，未满可复用；可强制刷新。
   检索失败保留旧文献并标注状态，不能把旧结果说成最新检索。
3. 结合长跑/恢复研究与 Banister–Morton 适能—疲劳框架、Seiler 强度分配、
   Daniels 强度分类，附出处、年份、具体用途和适用限制。
   未拟合个人模型参数、完整强度分布或 VDOT 时，不声称已经算出。
4. 回答末尾返回现有功能菜单；菜单只列出已实现功能。

`garmin_function_menu` 可随时查看菜单和规则，不联网。
当前共 12 个 MCP 工具、7 类用户功能。重启客户端以加载新增菜单工具和流程指令。

## 检查与维护

在本目录打开 PowerShell：

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe verify_live.py
codex mcp get garmin_local
```

`verify_live.py` 通过真实 MCP 子进程检查认证及各类数据读取，
会更新查询缓存，但只输出结果状态和数据大小。

移除 Codex 中的注册（不删除文件）：

```powershell
codex mcp remove garmin_local
```

首次修改前的配置备份位于 `%USERPROFILE%/.codex/config.toml.garmin-backup-*`。

参考：
- https://developer.garmin.com/gc-developer-program/personal/personal-api/
- https://github.com/garmin/connect-personal-api-python
# 专项数值与比赛计划

指导按两个优先级展示：第一，原目标的当前成绩差距、距离耐受、剩余时间、所需条件、原计划负荷警示，以及7日条件性巩固／降负荷安排；第二，更合理的训练意见和目标调整候选。目标调整不会自动写回。增加“近期跑步比赛／测试成绩”输入，保存日期、类型、距离和总分钟数，避免把日常慢跑当作竞技能力。只有近期同距离成绩可直接算成绩差；不同距离不自动外推，过期或未来日期不作为当前能力。

7日安排是工程保守模板，最多4次轻松跑，受最近7日和28日时长、频率、最长跑及当前恢复筛查共同约束；不是书籍原课表或最优达标方案。原计划触发单次距离激增时保留并标为“超负荷警示”，不当作过度训练诊断；停止／恢复／缺项状态不给出跑步剂量。2026-11-27定向核对Daniels、Pfitzinger出版社资料与2025–2026期刊，报告注明阅读范围、研究局限、适用方式和核对日期。该检索不代表已获得书籍全文或穷尽全部最新研究。

在“运动”页选择专项卡片，可分别保存跑步心率与配速、骑行心率／功率／速度、游泳米数／分组／每100米配速、攀岩等级／路线数量／休息。配速使用分:秒格式，例如跑步 `6:00`、游泳 `2:00`；保存后下次自动带入。

在“个人档案”页可保存赛事名称、日期、项目、距离、爬升、目标时间、优先级和赛道备注，以及真实的近期比赛／计时测试成绩。分析结合距赛事日期、恢复结论与可用的专项训练记录解释备赛背景。不同项目不换算负荷；比赛目标只作理论配速／速度换算，不自动变成训练区间，也不预测完赛。没有个人区间的指标明确标为待设置，安全筛查要求停止或恢复时不生成专项剂量。
