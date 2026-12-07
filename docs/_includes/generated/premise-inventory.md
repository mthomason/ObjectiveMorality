| Premise | Type | Owner | Version | Semantics ID | Required by |
| --- | --- | --- | --- | --- | --- |
| `universalized_result.self_collapse` | boolean | kantian | `1` | `kant.self_collapse.v1` | kantian |
| `universalized_result.contradiction_in_will` | boolean | kantian | `1` | `kant.contradiction_in_will.v1` | kantian |
| `consequences.net_utility` | integer | shared | `1` | `shared.net_utility.v1` | utilitarian, aristotelian, rossian |
| `consequences.time_horizon` | enum | shared | `1` | `shared.time_horizon.v1` | utilitarian, aristotelian, rossian |
| `consequences.net_flourishing` | integer | shared | `1` | `shared.net_flourishing.v1` | utilitarian, aristotelian, nietzschean, ethics_of_care |
| `cooperative_outcome.stable` | boolean | shared | `1` | `shared.stable_cooperation.v1` | aristotelian, nietzschean |
| `agent.virtues` | list | shared | `1` | `shared.virtues.v1` | aristotelian, nietzschean |
| `agent.vices` | list | shared | `1` | `shared.vices.v1` | aristotelian, nietzschean |
| `trust_impact.breach` | boolean | shared | `1` | `shared.trust_breach.v1` | contractualist, nietzschean |
| `cooperative_outcome.societal_trust_change` | integer | shared | `1` | `shared.societal_trust_change.v1` | contractualist, rossian, nietzschean, rawlsian |
| `duty_assessment.duties_upheld` | list | rossian | `1` | `rossian.duties_upheld.v1` | rossian |
| `duty_assessment.duties_violated` | list | rossian | `1` | `rossian.duties_violated.v1` | rossian |
| `agent.agent_type` | enum | rossian | `1` | `rossian.agent_type.v1` | rossian |
| `trust_impact.relationships_affected` | list | shared | `1` | `shared.relationships_affected.v1` | rossian, ethics_of_care |
| `consequences.power_expression` | integer | nietzschean | `1` | `nietzschean.power_expression.v1` | nietzschean |
| `action_description` | text | shared | `1` | `shared.action_description.v1` | ethics_of_care |
| `trust_impact.impact_type` | list | ethics_of_care | `1` | `care.impact_type.v1` | ethics_of_care |
| `consequences.individual_impact` | mapping | ethics_of_care | `1` | `care.individual_impact.v1` | ethics_of_care |
