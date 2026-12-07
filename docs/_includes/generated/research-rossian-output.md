```text
Engine version: 0.5.0
Engine revision: b3d7df7b4968753dd7c22832957867418563f129becd8fff1d3e23d5d43a0490

Monotonicity (core order IMPERMISSIBLE < CONFLICTING < PERMISSIBLE):
  MEDIUM/stranger: upheld-add 0, violated-add 0
  SHORT/friend: upheld-add 0, violated-add 0
  LONG/family + harm/trust modifiers: upheld-add 0, violated-add 0

Uncertainty threshold (2 + duties + relationships):
  empty -> CONFLICTING
  BENEFICENCE vs NON_MALEFICENCE -> IMPERMISSIBLE
  BENEFICENCE case, plus SELF_IMPROVEMENT upheld -> CONFLICTING
  BENEFICENCE case, plus three FRIEND relationships -> CONFLICTING

Adding relationships can lower a definite verdict:
  FIDELITY vs SELF_IMPROVEMENT -> PERMISSIBLE
  FIDELITY case, plus three FRIEND relationships -> CONFLICTING
```
