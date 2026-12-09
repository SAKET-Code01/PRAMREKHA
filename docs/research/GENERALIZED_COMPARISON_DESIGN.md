# Generalized Deterministic Comparison Design

Status: design proposal, not implemented. Current `backend/modules/assessment/service.py` has a finite dimension/unit registry, Celsius/Fahrenheit special handling, and explicit entity/property/time checks. It does not provide universal engineering semantics; current thresholds or mappings must not be portrayed as certified rules.

## Candidate approaches

| Concern | Option A | Option B | Recommendation |
|---|---|---|---|
| Units | Hand-maintained conversion table | UCUM codes + vetted parser/reference implementation | Store original display and canonical UCUM expression; permit conversion only when parser proves same dimension and conversion semantics. UCUM covers machine-readable science/engineering units, but affine/special units need explicit handling. |
| Quantity arithmetic | Binary float | Decimal lexical parsing + Decimal for scale/offset | Decimal for exact input/reproducible transforms where possible; report conversion precision and do not claim instrument uncertainty. |
| Time | Opaque strings/equality | Preserve source text + parse offset-aware instant/range | Preserve original exactly; normalize aware point instants to UTC. Naive local timestamps remain unresolved unless explicit source timezone context exists. Use IANA zone database only with timezone ID and tzdata version recorded. |
| Context | Compare only entity/property | Typed context dimensions with configured comparability policies | Minimal typed observation context: operating mode, load, location, method, measurement interval, environmental context, each with value/unit/source locator. Missing required context → unresolved. Never generic dict equality as proof of equivalence. |
| Policy | Global hidden thresholds | Versioned explicit policy | Immutable named/versioned policy; tolerance only from user-approved specification with source, scope, effective interval and unit. Default exact equality for compatible normalized values; no inferred tolerance. |

## Recommended pipeline

1. Validate both claims are in one project and reviewed; preserve exact source records.
2. Resolve entity only through stable same ID or an explicitly confirmed alias/link event. Similar label alone cannot equate entities.
3. Resolve predicate via versioned ontology mapping. Exact predicate is safe default; semantic aliases need reviewed mappings.
4. Validate value types and parse finite decimal quantities without altering raw strings.
5. Parse units using pinned UCUM rules. Unknown/invalid unit → `UNRESOLVED/UNIT_UNKNOWN`; dimension mismatch → `NOT_COMPARABLE/UNIT_DIMENSION_MISMATCH`. Offset units (e.g. Celsius/Fahrenheit) use explicit affine conversion, never scale-only conversion.
6. Parse source-reported time separately from processing/recording time. Normalize instants with offsets to UTC; intervals compare by overlap. Unknown timezone/ambiguous DST local time → unresolved. Different non-overlapping intervals mean not comparable for same-time contradiction, not conflict.
7. Evaluate required context fields under a versioned predicate-specific policy. Different known conditions → not comparable; missing required field → unresolved. No domain default.
8. Apply explicit value relation policy. If no source-specified tolerance exists, exact normalized equality may be `COMPATIBLE`; unequal values alone are `UNRESOLVED` or `CONTRADICTS` only when policy declares the measured property categorical/exclusive or authoritative tolerance/range exists. Never infer tolerance.
9. Persist reasons, policy/version, source refs and input snapshot.

Executable-style pseudocode:

```python
def compare(a, b, policy):
    if a.project_id != b.project_id: return error("CROSS_PROJECT")
    if not reviewed(a, b): return result("UNRESOLVED", "CLAIM_NOT_REVIEWED")
    entity = resolve_entity(a.entity_id, b.entity_id, confirmed_links_only=True)
    if entity == "different": return result("NOT_COMPARABLE", "ENTITY_MISMATCH")
    if entity == "unknown": return result("UNRESOLVED", "ENTITY_UNRESOLVED")
    prop = policy.resolve_predicate(a.predicate_id, b.predicate_id)
    if prop == "different": return result("NOT_COMPARABLE", "PROPERTY_MISMATCH")
    if prop == "unknown": return result("UNRESOLVED", "PROPERTY_UNRESOLVED")
    time = normalize_time(a.source_time, b.source_time, policy.time_rule)
    if time.unknown: return result("UNRESOLVED", "TIME_UNKNOWN")
    if not time.overlaps: return result("NOT_COMPARABLE", "TIME_NOT_OVERLAPPING")
    ctx = compare_required_context(a.context, b.context, policy.context_fields)
    if ctx.missing: return result("UNRESOLVED", "CONTEXT_INSUFFICIENT")
    if ctx.different: return result("NOT_COMPARABLE", "CONTEXT_MISMATCH")
    q1, q2 = parse_ucum_decimal(a.raw_value, a.ucum_code), parse_ucum_decimal(b.raw_value, b.ucum_code)
    if q1.unknown or q2.unknown: return result("UNRESOLVED", "UNIT_OR_VALUE_UNKNOWN")
    if q1.dimension != q2.dimension: return result("NOT_COMPARABLE", "UNIT_DIMENSION_MISMATCH")
    v1, v2 = convert_with_offset(q1, policy.base_unit), convert_with_offset(q2, policy.base_unit)
    tolerance = policy.explicit_tolerance_with_citation
    if tolerance is None:
        return result("COMPATIBLE" if v1 == v2 else "UNRESOLVED", "EXACT_MATCH" if v1 == v2 else "NO_APPROVED_TOLERANCE")
    return policy.evaluate(v1, v2, tolerance)
```

API compatibility: existing `comparability=pass|fail|unknown` and `relation=compatible_nonidentical|contradicts|unresolved` are established. Do not add public statuses until contracts are revised. Internally map `NOT_COMPARABLE` to `fail` + `relation=unresolved`, and unknown prerequisites to `unknown` + `unresolved`, while reason codes preserve the distinction. Existing `compatible_nonidentical` label should not imply tolerance-free agreement; rename only in a versioned API migration.

## Acceptance/regression matrix

- Same UCUM dimension with scale conversion (cm/m, kPa/Pa) produces equal normalized decimal and recorded conversion.
- Celsius/Fahrenheit affine conversion checks offset and scale.
- Incompatible dimensions are not compared.
- Missing/invalid unit is unresolved, never assumed.
- Numeric NaN/infinity/malformed lexical value rejected/unresolved.
- Explicit-offset timestamps normalize to same UTC instant; naive timestamps unresolved absent timezone.
- Different timezone labels with same instant compare equal; DST ambiguous values unresolved.
- Disjoint intervals not contradictions; overlapping interval behavior is policy-defined.
- Different confirmed entity IDs, similar names, unconfirmed aliases.
- Different predicates, only reviewed semantic alias equivalence.
- Missing or different load/mode/location/method context.
- No tolerance configured: unequal values do not become contradiction just due to numeric delta.
- Policy version and unit-data version retained in immutable assessment snapshot.

## Sources and trade-offs

- [UCUM official specification](https://ucum.org/ucum): compositional code system with special conversion semantics; more interoperable than local abbreviations but parser/version and licensing/source-data handling must be pinned.
- [UCUM source repository](https://github.com/ucum-org/ucum): canonical source XML is published; redistribution terms must be followed.
- [Python datetime documentation](https://docs.python.org/3/library/datetime.html): aware/naive distinction and UTC conversion semantics.
- `Decimal` vs float: decimal preserves decimal input representation for exact comparisons; physical measurements still have uncertainty not represented by Decimal. Use unit parser conversions with explicit precision policy.

Unresolved: chosen UCUM library and license review; ontology vocabulary governance; per-property context requirements; whether binary relation should be conservative unresolved absent tolerance (recommended); API v2 vocabulary; valid-time interval schema.
