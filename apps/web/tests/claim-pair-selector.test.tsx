import test from 'node:test'
import assert from 'node:assert/strict'
import { createElement } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import ClaimPairSelector from '../src/components/ClaimPairSelector'

test('renders two labeled claim selectors with the current values and options', () => {
  const markup = renderToStaticMarkup(createElement(ClaimPairSelector, {
    claims: [{ id: 'a', label: 'Claim A' }, { id: 'b', label: 'Claim B' }],
    value: ['a', ''], onChange: () => {},
  }))
  assert.match(markup, /aria-label="Claim 1"/)
  assert.match(markup, /aria-label="Claim 2"/)
  assert.match(markup, /Claim A/)
  assert.match(markup, /selected=""/)
})
