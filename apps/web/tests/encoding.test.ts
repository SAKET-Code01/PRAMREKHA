import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import test from 'node:test'

test('UI-facing Unicode values and UUIDs survive JSON transport unchanged', () => {
  const middleDot = String.fromCodePoint(0x00b7)
  const micro = String.fromCodePoint(0x00b5)
  const delta = String.fromCodePoint(0x0394)
  const degree = String.fromCodePoint(0x00b0)
  const emDash = String.fromCodePoint(0x2014)
  const text = `PRAMREKHA ${middleDot} Pump ${micro}-series ${delta} ${emDash} bearing 91 ${degree}C`
  const uuid = 'a12b0172-da3c-4292-b75f-181f28839067'
  const displayed = JSON.parse(JSON.stringify({ text, uuid }))
  assert.equal(displayed.text, text)
  assert.equal(displayed.uuid, uuid)
  assert.ok(text.includes(`${middleDot} Pump ${micro}`))
  assert.ok(text.includes(`91 ${degree}C`))
  assert.ok(text.includes(delta))

  const mojibake = [0x00c3, 0x00c2, 0x00e2, 0xfffd].map(code => String.fromCodePoint(code))
  for (const path of ['../src/App.tsx', '../src/data/upload.ts']) {
    const source = readFileSync(new URL(path, import.meta.url), 'utf8')
    for (const marker of mojibake) assert.equal(source.includes(marker), false, `${path} contains a suspicious encoding marker`)
  }
})
