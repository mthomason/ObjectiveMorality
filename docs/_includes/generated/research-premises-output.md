```text
Engine version: 0.5.0
Engine revision: 27b414158c0d73c54d7fe4ca2737f66d4cc262682ae7ee027f530b74140dede3

Context chains each engine reads (static AST analysis):
  Kantian          ['universalized_result', 'universalized_result.contradiction_in_will', 'universalized_result.self_collapse']
  Utilitarian      ['consequences', 'consequences.effective_utility', 'consequences.net_flourishing']
  Aristotelian     ['agent', 'agent.vices', 'agent.virtues', 'consequences', 'consequences.effective_utility', 'consequences.net_flourishing', 'consequences.time_horizon', 'cooperative_outcome', 'cooperative_outcome.stable']
  Contractualist   ['cooperative_outcome', 'cooperative_outcome.societal_trust_change', 'trust_impact', 'trust_impact.breach']
  Rossian          ['agent', 'agent.agent_type', 'consequences', 'consequences.net_utility', 'consequences.time_horizon', 'cooperative_outcome', 'cooperative_outcome.societal_trust_change', 'duty_assessment', 'duty_assessment.duties_upheld', 'duty_assessment.duties_violated', 'trust_impact', 'trust_impact.relationships_affected']
  Nietzschean      ['agent', 'agent.vices', 'agent.virtues', 'consequences', 'consequences.net_flourishing', 'consequences.power_expression', 'cooperative_outcome', 'cooperative_outcome.societal_trust_change', 'cooperative_outcome.stable', 'trust_impact', 'trust_impact.breach']
  Ethics of Care   ['action_description', 'action_description.lower', 'consequences', 'consequences.individual_impact', 'consequences.net_flourishing', 'trust_impact', 'trust_impact.impact_type', 'trust_impact.relationships_affected']
  Rawlsian         ['cooperative_outcome', 'cooperative_outcome.societal_trust_change']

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
