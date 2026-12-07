```text
Engine version: 0.5.0
Engine revision: 9d28043903bd2c0b4f039ee71e8309fcb6d20ef3aa772afe285899e0e415fd4b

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
