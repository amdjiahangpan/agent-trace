#!/usr/bin/env node

const fs = require('fs')
const path = require('path')
const PptxGenJS = require('pptxgenjs')

function readJson(filePath) {
  return JSON.parse(fs.readFileSync(filePath, 'utf8'))
}

function ensureDir(filePath) {
  fs.mkdirSync(path.dirname(filePath), { recursive: true })
}

function addBullets(slide, bullets, options) {
  const runs = []
  bullets.forEach((bullet, index) => {
    runs.push({ text: bullet, options: { bullet: true, breakLine: index < bullets.length - 1 } })
  })
  slide.addText(runs, options)
}

function createPresentation(plan, outputPath) {
  const pptx = new PptxGenJS()
  pptx.layout = plan.layout || 'LAYOUT_WIDE'
  pptx.author = plan.author || 'Claude Code'
  pptx.company = plan.company || 'Claude Code'
  pptx.subject = plan.subject || plan.title || 'Presentation'
  pptx.title = plan.title || 'Presentation'
  pptx.lang = 'zh-CN'
  pptx.theme = {
    headFontFace: plan.theme?.headFontFace || 'Aptos Display',
    bodyFontFace: plan.theme?.bodyFontFace || 'Aptos',
    lang: 'zh-CN'
  }

  const colors = {
    bg: plan.theme?.background || 'F8FAFC',
    titleBg: plan.theme?.titleBg || '0F172A',
    title: plan.theme?.title || 'FFFFFF',
    text: plan.theme?.text || '1E293B',
    muted: plan.theme?.muted || '475569',
    accent: plan.theme?.accent || '2563EB',
    card: plan.theme?.card || 'E2E8F0'
  }

  for (const spec of plan.slides || []) {
    const slide = pptx.addSlide()
    slide.background = { color: colors.bg }

    slide.addShape(pptx.ShapeType.rect, {
      x: 0, y: 0, w: 13.333, h: 0.9,
      line: { color: colors.titleBg, transparency: 100 },
      fill: { color: colors.titleBg }
    })

    slide.addText(spec.title || '', {
      x: 0.6, y: 0.22, w: 8.8, h: 0.38,
      fontFace: plan.theme?.headFontFace || 'Aptos Display',
      fontSize: 28,
      bold: true,
      color: colors.title,
      margin: 0
    })

    if (spec.layout === 'title') {
      slide.addText(spec.subtitle || '', {
        x: 0.8, y: 1.6, w: 11.8, h: 0.8,
        fontSize: 24,
        bold: true,
        color: colors.text,
        align: 'center',
        margin: 0
      })
      slide.addText(spec.tagline || '', {
        x: 1.4, y: 2.6, w: 10.5, h: 0.6,
        fontSize: 16,
        color: colors.muted,
        align: 'center',
        italic: true,
        margin: 0
      })
      continue
    }

    if (spec.layout === 'metrics') {
      const metrics = spec.metrics || []
      metrics.slice(0, 4).forEach((metric, index) => {
        const col = index % 2
        const row = Math.floor(index / 2)
        const x = 0.8 + col * 6.1
        const y = 1.5 + row * 2.1
        slide.addShape(pptx.ShapeType.roundRect, {
          x, y, w: 5.5, h: 1.55,
          rectRadius: 0.08,
          line: { color: colors.card, width: 1 },
          fill: { color: 'FFFFFF' }
        })
        slide.addText(String(metric.value || ''), {
          x: x + 0.3, y: y + 0.2, w: 2.2, h: 0.5,
          fontSize: 24, bold: true, color: colors.accent, margin: 0
        })
        slide.addText(metric.label || '', {
          x: x + 0.3, y: y + 0.8, w: 4.7, h: 0.35,
          fontSize: 14, color: colors.text, margin: 0
        })
      })
      continue
    }

    if (spec.layout === 'two-column') {
      addBullets(slide, spec.left || [], {
        x: 0.8, y: 1.4, w: 5.5, h: 3.8,
        fontSize: 18,
        color: colors.text,
        breakLine: false,
        margin: 0.08,
        paraSpaceAfterPt: 10
      })
      slide.addShape(pptx.ShapeType.roundRect, {
        x: 7.0, y: 1.4, w: 5.1, h: 3.6,
        rectRadius: 0.08,
        line: { color: colors.card, width: 1 },
        fill: { color: 'FFFFFF' }
      })
      slide.addText((spec.right || []).join('\n'), {
        x: 7.35, y: 1.75, w: 4.4, h: 2.8,
        fontSize: 18,
        color: colors.text,
        margin: 0
      })
      continue
    }

    addBullets(slide, spec.bullets || [], {
      x: 0.9, y: 1.45, w: 7.4, h: 3.9,
      fontSize: 20,
      color: colors.text,
      margin: 0.08,
      paraSpaceAfterPt: 12
    })

    slide.addShape(pptx.ShapeType.roundRect, {
      x: 8.9, y: 1.5, w: 3.5, h: 2.6,
      rectRadius: 0.08,
      line: { color: colors.card, width: 1 },
      fill: { color: 'FFFFFF' }
    })
    slide.addText(spec.calloutTitle || 'Key Takeaway', {
      x: 9.2, y: 1.8, w: 2.7, h: 0.3,
      fontSize: 16, bold: true, color: colors.accent, margin: 0
    })
    slide.addText(spec.calloutBody || '', {
      x: 9.2, y: 2.2, w: 2.7, h: 1.3,
      fontSize: 14, color: colors.text, margin: 0
    })
  }

  ensureDir(outputPath)
  return pptx.writeFile({ fileName: outputPath })
}

async function main() {
  const [, , planPath, outputPath] = process.argv
  if (!planPath || !outputPath) {
    console.error('Usage: create_pptx.js <plan.json> <output.pptx>')
    process.exit(1)
  }

  const plan = readJson(planPath)
  await createPresentation(plan, outputPath)
  console.log(`Created ${outputPath}`)
}

main().catch((error) => {
  console.error(error)
  process.exit(1)
})
