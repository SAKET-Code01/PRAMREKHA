# Pump P-101 synthetic showcase

Every row in `bearing-temperature-readings.csv` is fabricated for software demonstration and is not an operational record or engineering recommendation. It demonstrates two readings with the same entity, predicate, unit, and explicit timestamp, plus one reading with a missing timestamp.

## Walkthrough

1. Create a project named `Pump P-101 synthetic investigation`.
2. Register an Equipment entity with label `Pump P-101` and identifier `P-101`.
3. Upload the CSV through Sources. The three claims enter Pending Review and retain row/value-cell provenance.
4. Review the claims. Confirmation records workflow acceptance, not physical correctness.
5. In Workspace, compare the two timestamped temperature claims. The deterministic assessor should report a value conflict because they are comparable but differ by 24 degC under the current demo policy.
6. Compare either timestamped claim with the third reading. The missing timestamp should make comparability unknown and the relation unresolved.
7. Open the source from the claim card and check the retained source hash and row/cell locator.

Current entity management does not model Pump-to-bearing composition or source sensor objects, so this fixture's entity scope is Pump P-101. The missing-timestamp row intentionally stays incomplete; no timestamp is inferred.
