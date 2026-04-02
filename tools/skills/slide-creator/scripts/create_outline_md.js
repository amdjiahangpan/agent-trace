#!/usr/bin/env node

const fs = require('fs')
const path = require('path')

function readJson(filePath) {
  return JSON.parse(fs.readFileSync(filePath, 'utf8'))
}

function ensureDir(filePath) {
  fs.mkdirSync(path.dirname(filePath), { recursive: true })
}

function renderSlide(slide, index) {
  const lines = [`## Slide ${index + 1} — ${slide.title || `Untitled Slide ${index + 1}`}`]

  if (slide.layout) {
    lines.push(`- **Suggested layout**: ${slide.layout}`)
  }

  if (slide.points && slide.points.length > 0) {
    lines.push('- **Key points**:')
    slide.points.forEach((point) => {
      lines.push(`  - ${point}`)
    })
  }

  if (slide.callout) {
    lines.push(`- **Callout**: ${slide.callout}`)
  }

  if (slide.notes) {
    lines.push(`- **Notes**: ${slide.notes}`)
  }

  return lines.join('\n')
}

function renderOutline(data) {
  const lines = [`# ${data.title || 'Untitled Presentation'}`, '']

  if (data.audience) {
    lines.push(`- **Audience**: ${data.audience}`)
  }

  if (data.goal) {
    lines.push(`- **Goal**: ${data.goal}`)
  }

  if (data.theme) {
    lines.push(`- **Theme**: ${data.theme}`)
  }

  if (data.audience || data.goal || data.theme) {
    lines.push('')
  }

  ;(data.slides || []).forEach((slide, index) => {
    lines.push(renderSlide(slide, index))
    lines.push('')
  })

  return `${lines.join('\n').trim()}\n`
}

function main() {
  const [, , inputPath, outputPath] = process.argv
  if (!inputPath || !outputPath) {
    console.error('Usage: create_outline_md.js <outline.json> <output.md>')
    process.exit(1)
  }

  const data = readJson(inputPath)
  ensureDir(outputPath)
  fs.writeFileSync(outputPath, renderOutline(data), 'utf8')
  console.log(`Created ${outputPath}`)
}

main()
