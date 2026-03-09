# tools/skills/ — AI 技能库

> 从 `[tool-signal]` 累积整理生成的可复用操作手册和工作流 SOP。
> 由 AI 在任务过程中主动维护，用户说"整理工具"时触发整理。

---

## 生成规范（5 条）

1. 每个 skill 解决**一个**复用模式，不合并多个无关操作
2. 必须有 **"触发条件"** 和 **"执行步骤"** 两节
3. 文件名格式：`YYYY-MM-DD-<kebab-name>.md`（生成日期前缀）
4. **≥5 条相同 `[tool-signal]`** 才生成，单次观察不生成
5. 过时 skill 定期审查删除（无信号强化 → 删）

---

## Skill 文件模板

### 类型 1：AI 操作手册（最常见）

```markdown
# skill: <kebab-name>

> 生成日期：YYYY-MM-DD | 信号数：N 条

## 触发条件
用户说"..."，或任务涉及...

## 执行步骤
1. ...
2. ...
3. ...

## 输出格式
...

## 注意
- 常见错误 → 解决方法
- 边界情况
```

### 类型 2：工作流 SOP

```markdown
# skill: <kebab-name>

> 生成日期：YYYY-MM-DD | 信号数：N 条

## 触发条件
用户要求...，或检测到...

## 执行步骤
1. ...
2. ...

## 常见错误
- 错误现象 → 原因 → 解决
```

---

## [tool-signal] 记录格式

在 `memory/YYYY-MM-DD.md` 中用注释记录：

```markdown
<!-- [tool-signal] 观察 | 操作模式描述 → 建议工具类型（skill/script） -->
```

**示例：**
```markdown
<!-- [tool-signal] 观察 | 用户多次要求生成周报并上传 Confluence → skill: confluence-weekly-upload -->
<!-- [tool-signal] 观察 | 用户多次用 WebSearch 抓 GitHub Trending 数据 → skill: github-trending-fetch -->
```

---

## 整理流程（"整理工具"触发）

1. 扫描所有 `memory/*.md`，收集 `[tool-signal]` 条目
2. 按操作模式分组，≥5 条的生成对应 skill 文件
3. 写入 `tools/skills/YYYY-MM-DD-<name>.md`
4. 当日 memory 补写整理记录
5. 向用户输出：新增了哪些 skill，涉及多少信号

---

## 现有 Skills

（空 — 等 `[tool-signal]` 累积后自动生成）
