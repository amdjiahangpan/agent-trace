# Editing Presentations

来源：Anthropic 官方 `pptx` skill 的 `editing.md` 摘要版。

## 模板式编辑流程

当用户给了一个现有 PPTX 作为模板时，默认按下面流程处理。

### 1. 先分析模板

```bash
python scripts/thumbnail.py template.pptx
python3 -m markitdown template.pptx
```

目的：
- 看清每页布局
- 看清占位文字
- 给后续内容映射选模板页

### 2. 规划 slide mapping

先基于已经确认过的 Markdown 要点稿，把目标内容逐段映射到模板页上。

强制要求：**布局要有变化**，不要整份 deck 都变成单调的 title + bullets。

优先寻找：
- 多栏布局
- 图文组合页
- 大图叠字页
- quote / callout 页
- 分节页
- 大数字指标页
- icon grid / icon + text 页

### 3. 解包 PPTX

```bash
python scripts/office/unpack.py template.pptx unpacked/
```

### 4. 先做结构改动

结构调整必须先做完，再改内容：
- 删除不需要的 slides
- 复制要复用的 slides
- 调整顺序

重点：
- slide 顺序由 `ppt/presentation.xml` 的 `<p:sldIdLst>` 控制
- 删除 slide 后要清理孤儿文件
- 新增 slide 时不要手工拷贝 xml，优先用脚本辅助

### 5. 再改内容

逐页处理：
1. 读 slide XML
2. 找出所有占位内容
3. 替换文本、图、说明、标题、图注

规则：
- 优先用精确编辑，不要粗暴全局替换
- 标题、子标题、行内 label 要加粗
- 多条内容要拆成多个段落，不要挤成一大段
- 不要手写 unicode bullet，使用正规 bullet 结构

### 6. 清理

```bash
python scripts/clean.py unpacked/
```

### 7. 重新打包

```bash
python scripts/office/pack.py unpacked/ output.pptx --original template.pptx
```

## 常见坑

### 模板槽位比实际内容多

如果模板有 4 个成员位，但你只有 3 条数据：
- 不要只删文字
- 要把多余整组元素删掉（图 + 文本框 + 装饰）

### 替换文本长度变化

- 短文本通常安全
- 长文本容易溢出、换行失控
- 改完必须做视觉 QA

### 多项内容不要拼成一个段落

错误：
- Step 1、Step 2、Step 3 都塞在同一个 XML 段落里

正确：
- 每个步骤单独一个 `<a:p>`
- 标题部分加粗
- 继承原段落格式保持间距

### 引号

如果需要写 smart quotes，优先用 XML entity：
- `&#x201C;`
- `&#x201D;`
- `&#x2018;`
- `&#x2019;`

### 其他

- 文本前后空格要注意 `xml:space="preserve"`
- 不要用会破坏 namespace 的 XML 写法

## 建议

- 模板分析用于选布局
- 真正视觉 QA 用导出 PDF / 图片逐页检查
- 所有结构改动完成后，再并行改内容最稳
