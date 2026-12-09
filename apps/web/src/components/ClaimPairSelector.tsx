import type { ChangeEvent } from 'react'

export type ClaimPairOption = { id: string; label: string }

type Props = {
  claims: ClaimPairOption[]
  value: string[]
  onChange: (pair: string[]) => void
}

export default function ClaimPairSelector({ claims, value, onChange }: Props) {
  const select = (index: number) => (event: ChangeEvent<HTMLSelectElement>) => {
    const next = [...value]
    next[index] = event.target.value
    onChange(next)
  }

  return <div className="pair-selectors">
    {[0, 1].map(index => <label key={index}>Claim {index + 1}
      <select aria-label={`Claim ${index + 1}`} value={value[index] ?? ''} onChange={select(index)}>
        <option value="">Select confirmed claim</option>
        {claims.map(claim => <option key={claim.id} value={claim.id}>{claim.label}</option>)}
      </select>
    </label>)}
  </div>
}
