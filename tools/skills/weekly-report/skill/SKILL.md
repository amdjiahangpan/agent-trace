---
name: weekly-report
description: 基于 recurring.md 和参考模板生成真实 Agent 调研周报，强制实时抓取 4 个数据源并为每条关键数据保留来源。
---

# Weekly Report

用于生成 `notes/reports/weekly/YYYY-WNN-MM-DD.md`（示例：`2026-W15-04-10.md`） 周报，其中最后一段 `MM-DD` 为月日，不重复年份。

## 何时使用

- 今天是周一，需要生成 Agent 调研周报
- 用户要求“生成周报”“更新周报”“补本周周报”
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
3. 确认输出路径为 `notes/reports/weekly/YYYY-WNN-MM-DD.md`（示例：`2026-W15-04-10.md`）
4. 若已有同名文件，先 Read 现有文件，避免覆盖用户内容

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
- [ ] 已覆盖 4 个来源
- [ ] 所有关键数字都有来源
- [ ] 没有把“本次抓取顺序”写成“官方排名”
- [ ] 没有把猜测写成趋势
- [ ] 所有跨期比较都有明确对比基线
- [ ] 文件名符合 `YYYY-WNN-MM-DD.md`

### Step 5: 落盘

1. 生成最终 markdown
2. 写入 `notes/reports/weekly/YYYY-WNN-MM-DD.md`（示例：`2026-W15-04-10.md`）
3. 向用户汇报：哪些来源成功、哪些失败、哪些位置标了 `待验证`

## 生成时可直接复用的说明语句

- `本节数据基于 YYYY-MM-DD 实时抓取，未使用训练知识补全。`
- `以下排序为本次抓取展示顺序，不代表平台官方综合排名。`
- `本次未读取上期周报，因此不做跨期升降判断。`
- `该结论仅由单一数据源支持，暂不升格为跨源趋势。`

## 示例触发

- “生成这周的 Agent 调研周报”
- “按 recurring.md 和参考模板补一份周报，注意真实性”
- “更新 weekly report”
