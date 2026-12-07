# Assumptions made without waiting for replies (2026-12-07)

Instruction from Umar: do not wait for Person 1 / Person 3; assume the best answer and record it here.

| Open item | Assumed answer | Basis |
|---|---|---|
| D1 test robust and optimistic | both tested | user decision |
| D3 exact WCET main, separate below-WCET experiment | as done (E3, E4a) | user decision |
| D5 urgency = a' - m_{k'-1}(h), blocked when < 0 | accepted | equals Person 1's crossing-window slack in the all-met case; documented as heuristic ranking, safety from robust condition + look-ahead |
| D6 exact look-ahead as admission test | accepted for exact WCET | Person 1 reply (Q2) |
| Can the mechanism prove the first k'-1 new jobs meet? | yes under A1-A5 with exact WCET; only aim for it below WCET, robust condition as fallback | Person 1 reply (Q3) |
| Implement Theorem 5 | done (a20/forever.py) | Person 1 reply (Q5) |
| Review of the A4 sustainability proof | assumed acceptable for plain fixed priority; mechanism not covered; stated as "author's own, not independently reviewed" | no reply yet |
| Person 3 confirmation of mechanism wording (F2 files) | assumed fine | no reply yet |
| Lemmas 2-4, anomalous-job breakdown, no-commit split | done (F4, F5) | requested by user |
| AI-assistance paragraph | NOT added to the research document (user instruction); the guidelines require one | user instruction |
