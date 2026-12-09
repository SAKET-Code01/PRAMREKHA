import assert from 'node:assert/strict'
import test from 'node:test'
import { locateTextSelection } from '../src/data/textProvenance.ts'

test('TXT selection retains exact Unicode character offsets',()=>{
  const text='Pump \u0394 bearing at 91 \u00b0C \u2014 verified'
  const selected='91 \u00b0C'
  const result=locateTextSelection(text,selected)
  assert.deepEqual(result,{excerpt:selected,start_offset:text.indexOf(selected),end_offset:text.indexOf(selected)+selected.length})
  assert.equal(text.slice(result!.start_offset,result!.end_offset),selected)
})

test('TXT selection refuses absent or ambiguous passages',()=>{
  assert.equal(locateTextSelection('source','missing'),null)
  assert.equal(locateTextSelection('repeat repeat','repeat'),null)
})
