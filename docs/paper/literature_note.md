# Literature check for the ICIT 2027 paper (Day 1, 2026-12-09)

Method and limits: web searches only. I read search snippets, not full papers, except what the group already read earlier (Bernat 1999 report, refs [7]-[10] as listed in the research document). The Juhasz and Jantsch 2019 paper could not be opened (host blocked). "I found nothing" below is NOT proof that nothing exists.

## What the searches found (closest work first)
| Work | What it does (from snippets) | Difference from ours (as far as seen) |
|---|---|---|
| Shirazi, Kargahi, Thiele, "Resilient scheduling of energy-variable weakly-hard real-time systems", RTNS 2017 (our ref [7]) | Mode changes between (m,k) constraints; defines "transition windows" spanning jobs of two adjacent windows that must satisfy a constraint between the two modes | Closest to our crossing windows. Must be compared line by line before we claim the closed-form safe-switch conditions are new. Group read it earlier: re-check its transition-window condition against our Theorem 1 |
| Juhasz and Jantsch, "Dynamic Constraints for Mixed-Criticality Systems", 2019 | Title suggests constraints that change at runtime | NOT READ. Must be read before claiming novelty |
| Bernat and Cayssials, "Guaranteed on-line weakly-hard real-time systems", RTSS 2001 | Bi-modal scheduler: normal mode, panic mode with guarantees | Switches scheduler mode, not the contract; no wait-time analysis found |
| Real and Crespo, mode change survey, 2004 (ref [12]) | Classic mode-change protocols | Hard real-time mode changes, not weakly-hard history |
| Dunn/Davis et al., AMC-WH, RTNS 2015 (ref [8]) | Weakly-hard guarantees for low-criticality tasks after a criticality switch | Constraint of the degraded mode is fixed in advance |
| Seidel, Maggio, Allgoewer, arXiv 2603.20146, 2026 (ref [10]) | Switching controllers that use recent execution history | Switching is in the controller, constraint unchanged |
| DLR global scheduling of weakly-hard tasks (2025) | Raises a job to top priority class after misses | Constraint fixed; priority changes. Related to our boost class |
| Wang et al., cross-layer adaptation (NSF PAR 10314697) | Runtime choice of skipping patterns with schedulability and safety guarantees | Adapts skipping, not the constraint itself |
| Bernat, Burns, Llamosi 1999/2001 (our refs [1],[5]) | Weakly-hard theory, "harder than" relation (Theorem 5) | We use it as the base |

## Honest novelty statement (draft)
Possibly new, pending the two papers marked above: (a) exact closed-form conditions and delays (d_opt, d_rob) for when a weakly-hard task with a known miss history may switch to a stricter (a',k') contract, and a correction of a simplification in our own guide; (b) a preparation mechanism that boosts only the switching task's jobs, with an admission look-ahead and a guard, which commits about one job earlier than the robust rule under exact WCET; (c) a measured negative result: the mechanism's guarantees do not carry over below WCET (108 of 1,658 scenarios).
If Shirazi et al. already give the transition-window condition, claim (a) shrinks to verification plus the delay formulas, and the paper should lead with (b) and (c).

## Action items for the author (cannot be done from this session)
1. Read Juhasz and Jantsch 2019 (zenodo record 3613679) and the transition-window section of Shirazi et al. 2017; write down in two sentences whether either gives a safe-switch condition for a stricter contract.
2. Tell me the answer; the introduction and related-work text depends on it.
