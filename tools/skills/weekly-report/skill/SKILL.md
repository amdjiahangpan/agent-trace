---
name: weekly-report
description: 基于 recurring.md 和参考模板生成真实 Agent 调研周报，强制实时抓取 4 个数据源并为每条关键数据保留来源。
---

# Weekly Report

用于生成 `notes/reports/weekly/YYYY-WNN-MM-DD.md`（示例：`2026-W15-04-13.md`） 周报，其中最后一段 `MM-DD` 为**生成日（应为周一）的月日**，不重复年份。

## 周报时间规则（核心，不可违反）

**周报 = 周一生成上一个完整周（周一~周日）的回顾**。

| 维度 | 规则 |
|------|------|
| 触发日 | 默认每周一；如周一未触发，**任何后续日期补做仍按"上一完整周"为覆盖周期**，不得改成本周 |
| 覆盖周期 | **上一个完整 ISO 周（周一 00:00 ~ 周日 23:59）** |
| WNN | **覆盖周期所属的 ISO 周编号**（不是生成日所在周） |
| MM-DD | **生成日的月日**；规范化情况下应为 WNN+1 周的周一日期 |
| 当前周 | **永远不为当前正在进行的周生成报告**；当前周尚未结束，无完整数据 |

**示例**（假设今日是 2026-04-29 周三）：
- 上一完整周 = W17（2026-04-20 ~ 04-26）
- 应生成的报告 = `2026-W17-04-29.md`（WNN=覆盖周，MM-DD=今天）
- **错误做法**：生成 `2026-W18-...md` 覆盖 04-21~04-27（混合本周+上周）

**反面案例**（已修复）：
- ❌ `2026-W18-04-27.md` 覆盖 04-21~04-27 → 04-27 是 W18 周一，本周才刚开始；正确应是 `2026-W17-04-27.md` 覆盖 04-20~04-26
- ❌ `2026-W17-04-21.md` 覆盖 04-14~04-21 → 跨了 W16+W17 两周，且非完整周；正确应等 04-27 后生成 W17 周报

## 计算覆盖周期的标准 shell

```bash
TODAY=$(date +%Y-%m-%d)
DOW=$(date +%u)  # 1=Mon, 7=Sun
# 上周一 = 今天 - DOW 天
LAST_SUN=$(date -d "$TODAY -$DOW days" +%Y-%m-%d)
LAST_MON=$(date -d "$LAST_SUN -6 days" +%Y-%m-%d)
COVER_WEEK=$(date -d "$LAST_MON" +%V)  # WNN 取覆盖周
FILE="$(date -d "$LAST_MON" +%G)-W${COVER_WEEK}-$(date +%m-%d).md"
echo "覆盖：$LAST_MON ~ $LAST_SUN  文件：$FILE"
```

## 何时使用

- 今天是周一，生成上一周（周一~周日）的 Agent 调研周报
- 用户要求"生成周报""更新周报""补上周周报"——**永远理解为补上一完整周，不是本周**
- 需要基于 `tasks/recurring.md` 和 `notes/reports/参考模板.md` 产出真实周报

## 输入

- `tasks/recurring.md`
- `notes/reports/参考模板.md`
- 实时数据源（4 个必须全部覆盖）
  1. GitHub Trending weekly
  2. HuggingFace trending models
  3. OpenRouter models API
  4. arXiv cs.LG recent

## 输出

- 目标文件：`notes/reports/weekly/YYYY-WNN-MM-DD.md`（示例：`2026-W15-04-10.md`）
- 严格遵循 `notes/reports/参考模板.md` 结构
- 所有关键事实带来源 URL 和抓取日期

## 硬性真实性规则

1. 不得凭训练知识补数字、排名、价格、下载量、Stars、论文摘要。
2. 4 个数据源必须全部实时抓取，缺一不可。
3. 任一表格中的关键数字若未拿到实时来源，写 `待验证`，不得脑补。
4. 趋势结论必须能回指到至少 2 个不同来源；不能跨源印证的，只能写“单源观察”。
5. 周报默认只写“本次抓取时看到的事实”，不要伪装成历史连续追踪，除非你显式读取了上一期周报并标注对比来源。
6. 每个小节末尾保留“来源”行，至少包含 URL + 抓取日期。

## 操作步骤

### Step 1: 读取约束

1. Read `tasks/recurring.md`
2. Read `notes/reports/参考模板.md`
3. **先按上文 shell 计算覆盖周期与 WNN**，确认输出路径 `notes/reports/weekly/YYYY-W<覆盖周>-<生成日MMDD>.md`
4. 若已有同名文件，先 Read 现有文件，避免覆盖用户内容
5. **绝不为当前进行中的周生成报告**——若计算结果是当前周，停止并提示用户

### Step 2: 实时抓取四类数据

优先使用可联网工具抓取；每类来源至少记录：页面/API URL、抓取日期、关键原始字段。

- GitHub Trending: `https://github.com/trending?since=weekly`
- HuggingFace: `https://huggingface.co/models?sort=trending`
- OpenRouter: `https://openrouter.ai/api/v1/models?limit=20`
- arXiv: `https://arxiv.org/list/cs.LG/recent`

如果某源抓取失败：
- 继续完成其他部分
- 在对应章节明确写“本次抓取失败”与失败源 URL
- 不得拿旧数据或常识回填

### Step 3: 生成内容时的字段要求

#### 1️⃣ GitHub Trending 热门项目
- 表格字段必须是：`项目 | 描述 | Stars | 增量 | 语言`
- “增量”必须来自当前 weekly trending 页面显示，不得估算
- “重点项目详解”只挑 1-3 个，并附来源

#### 2️⃣ HuggingFace 热门模型
- 表格字段必须是：`排名 | 模型 | 发布方 | 下载量 | Likes | 类型`
- Top5+ 可写 5 条或更多，但每条都要有来源页可追溯
- “新上榜/跌出榜”只有在你确实读取了可对比数据时才写；否则写“本次未做跨期比对”

#### 3️⃣ OpenRouter LLM 排行 TOP
- 表格字段必须是：`排名 | 模型 | 上下文 | 输入价格 | 输出价格 | 特点`
- 排名依据必须在文中说明：若 API 未提供官方 rank，就写“按本次筛选顺序展示”，不要假称官方排行榜
- “新增/下架”“价格趋势”只有在确有对比基线时才写；否则写“本次未做跨期比对”

#### 4️⃣ arXiv 精选论文
- 选 3-5 篇
- 每篇必须含：标题、arXiv 链接、2-3 句摘要、与 Agent/LLM/推理效率相关性
- 摘要必须来自论文摘要或可靠实时页面，不得自编

#### 5️⃣ 本期趋势观察
- 仅输出 3-5 条
- 每条后面注明：`[跨源印证: GitHub + HuggingFace]` 或 ` [单源观察: OpenRouter]`
- 不能印证的结论，不要升格为行业趋势

### Step 4: 写入前自检

写入前逐项检查：
- [ ] **WNN 是上一完整周的编号，不是本周**
- [ ] **覆盖周期是周一~周日的完整 7 天**
- [ ] 已覆盖 4 个来源
- [ ] 所有关键数字都有来源
- [ ] 没有把"本次抓取顺序"写成"官方排名"
- [ ] 没有把猜测写成趋势
- [ ] 所有跨期比较都有明确对比基线
- [ ] 文件名 `YYYY-W<覆盖周>-<生成日MMDD>.md`，与头部"覆盖周期"一致

### Step 5: 落盘

1. 生成最终 markdown
2. 写入 `notes/reports/weekly/YYYY-WNN-MM-DD.md`（示例：`2026-W15-04-10.md`）
3. 向用户汇报：哪些来源成功、哪些失败、哪些位置标了 `待验证`

### Step 6: 上传 Confluence（用户要求时）

> `publish-report.py` 是本地私有脚本，不随仓库发布；不存在则跳过本步。

```bash
python3 agent-trace/tools/scripts/publish-report.py agent-trace/notes/reports/weekly/YYYY-WNN-MM-DD.md --dry-run  # 看计划
python3 agent-trace/tools/scripts/publish-report.py agent-trace/notes/reports/weekly/YYYY-WNN-MM-DD.md
```

- 页面标题 = 周报 H1，挂在「📅 周报」索引页下；同名页已存在则覆盖更新（保留版本历史），否则新建
- 指向其他周报文件的相对链接自动改为 Confluence 页面链接；索引表追加 `期数 | 覆盖周期 | 发布日期 | 页面` 一行（已有则跳过）
- 脚本会回读页面与索引页校验，输出页面 URL；把页面 ID、索引页版本写入 `tasks/recurring.md` 执行记录和当日 memory

## 生成时可直接复用的说明语句

- `本节数据基于 YYYY-MM-DD 实时抓取，未使用训练知识补全。`
- `以下排序为本次抓取展示顺序，不代表平台官方综合排名。`
- `本次未读取上期周报，因此不做跨期升降判断。`
- `该结论仅由单一数据源支持，暂不升格为跨源趋势。`

## 示例触发

- “生成这周的 Agent 调研周报”
- “按 recurring.md 和参考模板补一份周报，注意真实性”
- “更新 weekly report”
