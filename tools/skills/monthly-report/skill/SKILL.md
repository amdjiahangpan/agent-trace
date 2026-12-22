---
name: monthly-report
description: 基于 recurring.md 和参考模板生成真实月报，强制实时抓取 4 个数据源，并对跨月比较、厂商格局和下月展望施加证据约束。
---

# Monthly Report

用于生成 `notes/reports/monthly/YYYY-MM.md` 月报。

## 何时使用

- 今天是每月 1 日，需要生成月度总结报告
- 用户要求“生成月报”“补上月报”“更新月度 AI 报告”
- 需要严格按模板输出，并保证数据真实性

## 输入

- `tasks/recurring.md`
- `notes/reports/参考模板.md`
- `notes/reports/monthly/` 下上一期月报（若存在，仅用于可验证对比）
- 实时数据源（4 个必须全部覆盖）
  1. GitHub Trending monthly
  2. HuggingFace trending models
  3. OpenRouter models API
  4. arXiv cs.LG recent

## 输出

- 目标文件：`notes/reports/monthly/YYYY-MM.md`
- 严格遵循 `notes/reports/参考模板.md`，并补齐月报专属章节
- 所有关键事实带来源 URL 和抓取日期

## 硬性真实性规则

1. 所有数据必须通过实时抓取获得；不能凭记忆写“本月 Top”“价格下降”“厂商领先”。
2. 4 个来源必须全部出现；失败来源要显式记录失败，不得用旧值顶替。
3. 任何“上涨/下降/新上榜/跌出榜/新增/下架”都必须有可读的对比基线；没有基线就写“本次未做跨月比对”。
4. “厂商格局分析”必须基于报告内已出现的数据和可验证外部事实，不能写空泛判断。
5. “下月展望”只能写有证据支撑的观察性预测，措辞必须保守，不能伪装成确定事实。
6. 无法验证的数据统一标记 `待验证` 或 `训练知识，待验证`。

## 操作步骤

### Step 1: 读取约束与归档情况

1. Read `tasks/recurring.md`
2. Read `notes/reports/参考模板.md`
3. 检查 `notes/reports/monthly/` 是否存在上月文件
4. 若本月文件已存在，先 Read 现有文件，避免覆盖用户内容

### Step 2: 实时抓取四类数据

- GitHub Trending: `https://github.com/trending?since=monthly`
- HuggingFace: `https://huggingface.co/models?sort=trending`
- OpenRouter: `https://openrouter.ai/api/v1/models?limit=20`
- arXiv: `https://arxiv.org/list/cs.LG/recent`

抓取失败处理：
- 保留失败说明
- 不得复用旧月报的数字冒充本月数据
- 对依赖该来源的分析降级为“无法验证”

### Step 3: 月报各节写作约束

#### 1️⃣ GitHub Trending 热门项目
- 使用 `since=monthly`
- 可加入 Stars 绝对值 Top7，但必须都可追溯
- 若无上月基线，不写“新晋/跌出”

#### 2️⃣ HuggingFace 热门模型
- 可写 `新上榜 / 连续霸榜 / 跌出榜`
- 但只有在读取了上期月报或其他明确对比数据后才能下结论
- 否则统一写：`本次未做跨月榜单对比`

#### 3️⃣ OpenRouter LLM 排行
- 若 API 没有官方排行字段，不要写“月度排行 Top”，改写为“本次抓取重点模型”或“按筛选顺序展示”
- “价格走势”必须有对比基线；否则写“本次未做跨月价格对比”

#### 4️⃣ arXiv 精选论文
- 选 5 篇以内
- 每篇必须包含标题、链接、摘要、相关性说明
- 摘要必须来自实时来源

#### 5️⃣ 本月趋势观察
- 只写 3-5 条
- 每条至少引用 2 个来源，或明确标记为单源观察

#### 🏢 厂商格局分析（月报专属）
- 允许分析 OpenAI / Anthropic / Google / Meta / 字节 / 百度 / 阿里等
- 但每一行必须锚定到报告里已有项目、模型、论文或外部实时新闻
- 若缺少可靠来源，不要硬写该厂商动态

#### 📅 下月展望（月报专属）
- 只能写“关注点/可能延续的趋势/需要验证的方向”
- 不写确定性预测
- 每个展望点后附简短证据来源说明

### Step 4: 写入前自检

- [ ] 4 个来源全部覆盖
- [ ] 月报专属章节已补齐
- [ ] 所有跨月结论都有对比基线
- [ ] 所有厂商判断都能回链到报告内证据
- [ ] 所有预测语气保守，不冒充事实
- [ ] 文件名符合 `YYYY-MM.md`

### Step 5: 落盘

1. 生成最终 markdown
2. 写入 `notes/reports/monthly/YYYY-MM.md`
3. 向用户汇报：成功来源、失败来源、跨月比较是否成立、哪些条目标为 `待验证`

### Step 6: 上传 Confluence（用户要求时）

> `publish-report.py` 是本地私有脚本，不随仓库发布；不存在则跳过本步。

```bash
python3 agent-trace/tools/scripts/publish-report.py agent-trace/notes/reports/monthly/YYYY-MM.md --dry-run  # 看计划
python3 agent-trace/tools/scripts/publish-report.py agent-trace/notes/reports/monthly/YYYY-MM.md
```

- 页面标题 = 月报 H1，挂在「📆 月报」索引页下；同名页已存在则覆盖更新，否则新建
- 指向周报文件的相对链接自动改为 Confluence 页面链接；索引表追加 `期数 | 发布时间` 一行（已有则跳过）
- 脚本会回读页面与索引页校验，输出页面 URL；把页面 ID、索引页版本写入 `tasks/recurring.md` 执行记录和当日 memory

## 推荐措辞

- `本节数据基于 YYYY-MM-DD 实时抓取，未使用训练知识补全。`
- `由于未读取可比的上月基线，本次不做跨月升降判断。`
- `以下结论属于观察性判断，需在下月继续验证。`
- `该厂商结论基于本报告内列出的模型/API/项目动态，不代表完整市场份额。`

## 示例触发

- “生成 4 月月报，别编数据”
- “按 recurring.md 和参考模板写月度总结报告”
- “补 monthly report，所有结论要可追溯”
