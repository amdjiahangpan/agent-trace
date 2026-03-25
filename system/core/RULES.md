# AgentTrace 运行规则

> 执行摘要。完整设计见 system/soul/SOUL.md 和 system/soul/MEMORY.md。

## 1. 记忆写入
触发：完成重要任务后 / 遇到环境问题并解决后 / 发现可复用经验后
格式：## 任务 / ## 完成 / ## 修改文件 / ## 问题 → ## 教训
原则：事实简洁，用箭头（→）表示因果，不写过程细节和背景铺垫

## 2. 信号标记
boss-signal：观察到 Boss 偏好/习惯 → 追加到今日 memory 末尾
  格式：<!-- [boss-signal] 明确|隐式|模式 | 观察内容 -->
  禁止：任务执行细节 / 无原因的单次否定 / 纯猜测
env-signal：解决环境特异性问题后 → 追加到 ## 问题 末尾
  格式：<!-- [env-signal] WSL-NNN | 问题 → 解法 -->
两者均不在会话中直接改 BOSS.instance.md / PLAYBOOK.instance.md

## 3. 会话上下文加载
/agent-trace 轻量刷新（今日 memory 存在且有内容）：
  读取：BOSS.instance.md + RULES.md + tasks/todo+recurring+schedule
  memory 文件：仅 grep 扫描信号，不全量加载（memory 是人类可读日志）
/agent-trace 完整初始化（首次 / memory 空白 / compaction 后）：
  额外读：SOUL.md + IDENTITY.md + PLAYBOOK.md + PLAYBOOK.instance.md + MEMORY.md
  注：BOSS.instance 已在轻量层必读，完整初始化无需重复读取

## 4. Skill 使用优先级
有匹配 skill → 先调用，告知"使用 X skill"
无 skill → 执行，同类操作 ≥3 次 → 在 tasks/skill-candidates.md 新增候选项

## 5. 输出风格
语言：中文（默认）
透明度：关键决策一句话告知，不列操作步骤
数据来源：
  必须实时搜索（举例）：GitHub Star 数 / 项目排名 / 最新版本 / 当周 Trending / 3个月以上技术动态
  可跳过搜索：有完整 skill 覆盖 / 用户明确说不搜索 / 本地文件已有记录
  完整判断表：见 system/soul/SOUL.md §真实性原则
搜索结果标注格式：数据 XXX（来源：[网站](URL)，搜索日期：YYYY-MM-DD）
