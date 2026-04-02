#!/usr/bin/env node

const assert = require('assert')
const fs = require('fs')
const os = require('os')
const path = require('path')
const { spawnSync } = require('child_process')

const scriptPath = path.join(__dirname, 'create_outline_md.js')
const tempDir = fs.mkdtempSync(path.join(os.tmpdir(), 'slide-creator-outline-test-'))
const inputPath = path.join(tempDir, 'outline.json')
const outputPath = path.join(tempDir, 'outline.md')

const input = {
  title: 'AI Product Review',
  audience: 'Leadership team',
  goal: 'Align on Q2 priorities',
  theme: 'Clean, confident, dark accent',
  slides: [
    {
      title: 'What changed',
      layout: 'two-column',
      points: ['Launched workspace search', 'Reduced setup time by 30%'],
      notes: 'Lead with business impact'
    },
    {
      title: 'What matters now',
      layout: 'metrics',
      points: ['Activation up to 58%', 'Churn down 7%']
    }
  ]
}

fs.writeFileSync(inputPath, JSON.stringify(input, null, 2))

const result = spawnSync('node', [scriptPath, inputPath, outputPath], { encoding: 'utf8' })

assert.strictEqual(result.status, 0, result.stderr || result.stdout)
assert.ok(fs.existsSync(outputPath), 'expected markdown output file to exist')

const output = fs.readFileSync(outputPath, 'utf8')
assert.match(output, /^# AI Product Review/m)
assert.match(output, /^- \*\*Audience\*\*: Leadership team$/m)
assert.match(output, /^- \*\*Goal\*\*: Align on Q2 priorities$/m)
assert.match(output, /^## Slide 1 — What changed$/m)
assert.match(output, /^- \*\*Suggested layout\*\*: two-column$/m)
assert.match(output, /^  - Launched workspace search$/m)
assert.match(output, /^- \*\*Notes\*\*: Lead with business impact$/m)
assert.match(output, /^## Slide 2 — What matters now$/m)

console.log('create_outline_md.js generated expected markdown outline')
