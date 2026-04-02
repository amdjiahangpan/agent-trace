# PptxGenJS 指南摘要

来源：Anthropic 官方 `pptx` skill 的 `pptxgenjs.md`，这里保留高频用法与常见坑。

## 基本结构

```javascript
const pptxgen = require('pptxgenjs')

const pres = new pptxgen()
pres.layout = 'LAYOUT_WIDE'
pres.author = 'Your Name'
pres.title = 'Presentation Title'

const slide = pres.addSlide()
slide.addText('Hello World!', {
  x: 0.5, y: 0.5, w: 8, h: 1,
  fontSize: 36,
  color: '363636'
})

pres.writeFile({ fileName: 'Presentation.pptx' })
```

## 常用布局尺寸

- `LAYOUT_16x9`: 10 x 5.625
- `LAYOUT_16x10`: 10 x 6.25
- `LAYOUT_4x3`: 10 x 7.5
- `LAYOUT_WIDE`: 13.3 x 7.5

## 文本

### 普通文本

```javascript
slide.addText('Title', {
  x: 0.5, y: 0.3, w: 9, h: 0.6,
  fontSize: 28,
  bold: true,
  color: '1E293B',
  margin: 0
})
```

### 多行 / 富文本

```javascript
slide.addText([
  { text: 'Line 1', options: { breakLine: true } },
  { text: 'Line 2', options: { breakLine: true } },
  { text: 'Line 3' }
], { x: 0.5, y: 1, w: 8, h: 2 })
```

### Bullet 正确写法

```javascript
slide.addText([
  { text: 'First item', options: { bullet: true, breakLine: true } },
  { text: 'Second item', options: { bullet: true } }
], { x: 0.8, y: 1.4, w: 8.5, h: 2 })
```

不要直接写 `•`，否则会出现双 bullet。

## 形状

```javascript
slide.addShape(pres.shapes.RECTANGLE, {
  x: 0.8, y: 1.2, w: 3, h: 1.6,
  fill: { color: 'F8FAFC' },
  line: { color: 'CBD5E1', width: 1 }
})
```

## 图片

```javascript
slide.addImage({
  path: 'chart.png',
  x: 5.8, y: 1.0, w: 3.2, h: 2.4
})
```

可用：
- `path`
- `data`（base64）
- `sizing: contain | cover | crop`

## 图表

默认图表较旧，建议显式设置：
- `chartColors`
- `chartArea`
- `catAxisLabelColor`
- `valAxisLabelColor`
- `valGridLine`
- `showLegend`
- `showValue`

## 常见坑

1. **hex 颜色不要带 `#`**

```javascript
color: 'FF0000'   // 对
color: '#FF0000'  // 错
```

2. **不要用 8 位 hex 表示透明度**

错误：
```javascript
color: '00000020'
```

应改用单独 `opacity`。

3. **bullet 用 `bullet: true`，不要手写 unicode bullet**

4. **多段文本换行要用 `breakLine: true`**

5. **不要复用同一个 options 对象**

PptxGenJS 会原地修改对象。每次调用都创建新对象。

6. **文本框有内边距**

和图标、线条严格对齐时，记得 `margin: 0`。

7. **不要滥用 rounded rectangle + 矩形覆盖条**

圆角区域会露出来，效果很差。

## 推荐实践

- 每页至少一个视觉元素
- 用卡片、对比、流程、图标、图表替代纯文字
- 标题字号和正文拉开明显层级
- 所有页面统一边距和间距体系
- 生成后一定导出并逐页检查
