# Tasks Directory Initialization

> 初始化 tasks/ 目录的模板文件

## 使用方法

### 首次设置

在工作区根目录执行以下命令：

```bash
# 创建 tasks 目录（如果不存在）
mkdir -p tasks

# 复制模板文件到 tasks/ 目录
cp templates/tasks-init/*.md tasks/
```

或手动创建：

```bash
cd tasks
cp ../templates/tasks-init/todo.md .
cp ../templates/tasks-init/in-progress.md .
cp ../templates/tasks-init/done.md .
cp ../templates/tasks-init/backlog.md .
```

### 文件说明

| 文件 | 用途 |
|------|------|
| `todo.md` | 待办任务列表（按优先级分类） |
| `in-progress.md` | 正在进行的任务 |
| `done.md` | 已完成的任务记录（按月份归档） |
| `backlog.md` | 未来计划和想法池 |

### 注意事项

- tasks/ 目录在 .gitignore 中被排除（个人任务数据）
- 模板文件在 templates/tasks-init/ 中保存（上传到 GitHub）
- 每次克隆仓库后需要重新初始化 tasks/ 目录
