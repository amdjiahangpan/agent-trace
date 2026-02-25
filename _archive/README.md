# 回收站 (_archive)

AI 删除文件时的安全备份机制，类似系统回收站。

---

## 🗑️ 工作原理

### 删除流程

当 AI 需要删除用户数据时：

1. **先备份**：移动到 `_archive/<YYYY-MM-DD>/<original-path>/`
2. **记录元数据**：创建 `.metadata.json` 记录删除信息
3. **确认删除**：告知用户已备份并删除

### 自动清理

- **保留期**：30 天
- **清理脚本**：`scripts/cleanup-archive.sh`
- **执行方式**：手动执行或定时任务（可选）

---

## 📁 目录结构

```
_archive/
├── README.md                   # 本文件
├── 2026-02-25/                 # 删除日期
│   ├── projects/               # 原始路径
│   │   └── old-project/
│   │       ├── plan.md
│   │       ├── tasks.md
│   │       └── .metadata.json  # 删除元数据
│   └── notes/
│       └── daily/
│           ├── 2026-01-15.md
│           └── .metadata.json
├── 2026-02-26/
│   └── ...
└── .cleanup-log               # 清理日志
```

---

## 📋 元数据格式

`.metadata.json`:
```json
{
  "deletedAt": "2026-02-25T14:30:00Z",
  "originalPath": "claude-assistant/projects/old-project/",
  "deletedBy": "AI Assistant",
  "reason": "User requested cleanup of inactive projects",
  "fileCount": 4,
  "totalSize": "12.5 KB",
  "expiresAt": "2026-03-27T14:30:00Z"
}
```

---

## 🔄 恢复操作

### 方法 1: 手动恢复

```bash
# 查看可恢复的文件
ls -la _archive/2026-02-25/

# 恢复整个目录
cp -r _archive/2026-02-25/projects/old-project/ projects/

# 或让 AI 帮你恢复
"从回收站恢复 old-project 项目"
```

### 方法 2: AI 辅助恢复

```
"查看回收站有什么"
"恢复 2026-02-25 删除的 old-project"
"恢复最近删除的笔记"
```

---

## 🛡️ 安全规则

### AI 必须遵守

1. ✅ **删除前必须备份**（除非用户明确说"不备份直接删除"）
2. ✅ **告知备份位置**（"已备份到 _archive/YYYY-MM-DD/"）
3. ✅ **记录元数据**（谁删的、为什么删、何时过期）
4. ❌ **不自动清理 30 天内的备份**（需要手动或脚本执行）
5. ❌ **不删除 _archive/ 本身**

### 用户例外

用户可以说：
- "直接删除，不备份"
- "永久删除 _archive/ 中的所有内容"
- "清空回收站"

---

## 🧹 清理策略

### 自动清理（需手动执行脚本）

```bash
# 清理 30 天前的备份
bash scripts/cleanup-archive.sh

# 查看将被清理的内容（预览模式）
bash scripts/cleanup-archive.sh --dry-run

# 强制清理所有备份（危险！）
bash scripts/cleanup-archive.sh --force-all
```

### 定时任务（可选）

```bash
# 添加 cron job（每周日凌晨 2 点）
0 2 * * 0 cd /path/to/workspace && bash claude-assistant/scripts/cleanup-archive.sh >> claude-assistant/_archive/.cleanup-log 2>&1
```

---

## 📊 使用示例

### 场景 1: 删除旧项目

```
用户: "删除 old-blog 项目"
AI:
  1. 备份到 _archive/2026-02-25/projects/old-blog/
  2. 创建元数据记录
  3. 删除原文件
  4. 告知："已删除 old-blog 项目，备份保留 30 天（到 2026-03-27）"
```

### 场景 2: 清理过期笔记

```
用户: "清理 1 月份的每日笔记"
AI:
  1. 备份到 _archive/2026-02-25/notes/daily/
  2. 记录元数据
  3. 告知："已备份 15 个笔记文件到回收站"
```

### 场景 3: 恢复误删内容

```
用户: "糟糕，刚才删除的 old-blog 还需要"
AI:
  1. 查看 _archive/2026-02-25/projects/old-blog/
  2. 恢复到原位置
  3. 告知："已从回收站恢复 old-blog 项目"
```

---

## 🚨 重要提醒

1. **_archive/ 目录在 .gitignore 中**（不上传到 GitHub）
2. **不是永久备份**（仅 30 天缓冲期）
3. **重要数据请手动备份**（使用 Git 或外部备份工具）
4. **清理脚本需手动执行**（AI 不会自动清理，防止意外丢失）

---

## 🔍 故障排查

### 找不到备份？

```bash
# 搜索所有备份
find _archive/ -name "*.md" -type f

# 按日期查看
ls -lt _archive/
```

### 空间不足？

```bash
# 查看回收站占用
du -sh _archive/

# 手动清理旧备份
rm -rf _archive/2026-01-*
```

---

**这个回收站是你的安全网，30 天缓冲期给你后悔的机会。** 🛡️
