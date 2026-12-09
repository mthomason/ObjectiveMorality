```text
Engine version: 0.7.0
Engine revision: c96cca149c5649ef11399d043707d65a856cde274912397d41e928ddaa61f712

Declared premise dependencies (from engine contracts):
  Kantian          ['universalized_result.self_collapse', 'universalized_result.contradiction_in_will']
  Utilitarian      ['consequences.net_utility', 'consequences.time_horizon', 'consequences.net_flourishing']
  Aristotelian     ['consequences.net_flourishing', 'consequences.net_utility', 'consequences.time_horizon', 'cooperative_outcome.stable', 'agent.virtues', 'agent.vices']
  Contractualist   ['trust_impact.breach', 'cooperative_outcome.societal_trust_change']
  Rossian          ['duty_assessment.duties_upheld', 'duty_assessment.duties_violated', 'consequences.time_horizon', 'agent.agent_type', 'consequences.net_utility', 'cooperative_outcome.societal_trust_change', 'trust_impact.relationships_affected']
  Nietzschean      ['consequences.power_expression', 'consequences.net_flourishing', 'cooperative_outcome.societal_trust_change', 'cooperative_outcome.stable', 'trust_impact.breach', 'agent.virtues', 'agent.vices']
  Ethics of Care   ['action_description', 'trust_impact.impact_type', 'trust_impact.relationships_affected', 'consequences.individual_impact', 'consequences.net_flourishing']
  Rawlsian         ['cooperative_outcome.societal_trust_change']

Historical observation: context chains in legacy engine source (static AST):
  Kantian          []
  Utilitarian      []
  Aristotelian     []
  Contractualist   []
  Rossian          []
  Nietzschean      []
  Ethics of Care   ['trust_impact', 'trust_impact.impact_type']
  Rawlsian         []
  The AST probe does not see typed premise views and does not expand method calls.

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

Engine subset (MoralEngineRunner):
A one-engine runner completed with: Kantian
```
