```text
Engine version: 0.5.0
Engine revision: e000e6db1d32915758f688164e87c3a649d2a1243b9cd3ee113c7bf632e40b0a

Context chains each engine reads (static AST analysis):
  Kantian          []
  Utilitarian      []
  Aristotelian     []
  Contractualist   []
  Rossian          []
  Nietzschean      []
  Ethics of Care   ['trust_impact', 'trust_impact.impact_type']
  Rawlsian         []

Inclusion-minimal sufficient point-assignments:
  Kantian:
    {'self_collapse': True} => IMPERMISSIBLE
    {'contradiction_in_will': True} => IMPERMISSIBLE
    {'self_collapse': False, 'contradiction_in_will': False} => PERMISSIBLE
  Rawlsian:
    {'trust': -2} => UNJUST
    {'trust': -1} => UNJUST
    {'trust': 0} => JUST
    {'trust': 1} => JUST
    {'trust': 2} => JUST
  Contractualist:
    {'breach': True} => IMPERMISSIBLE
    {'trust': -2} => IMPERMISSIBLE
    {'trust': -1} => IMPERMISSIBLE
    {'breach': False, 'trust': 0} => PERMISSIBLE
    {'breach': False, 'trust': 1} => PERMISSIBLE
    {'breach': False, 'trust': 2} => PERMISSIBLE

Rawlsian: the maximally permissive value-sets that still determine the verdict:
    trust in (-2, -1) => UNJUST
    trust in (0, 1, 2) => JUST

Adaptive worst-case number of additional assessments from no premises:
  Kantian          2
  Rawlsian         1
  Contractualist   2

Default context: every premise is defaulted, none is 'unknown':
  Kantian          Permissible
  Utilitarian      Neutral
  Aristotelian     Continent
  Contractualist   Permissible
  Rossian          Conflicting
  Nietzschean      Slave Good
  Ethics of Care   Neutral
  Rawlsian         Just

Engine-subset limitation (MoralEngineRunner):
A one-engine runner raises KeyError: 'Contractualist'
```
