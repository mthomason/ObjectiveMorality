# One tradition per file

Each module contains one ethical tradition's engine. The question in the right-hand
column is the question its `evaluate` method answers.

| File | Engine | The question it asks |
|---|---|---|
| [`kantian.py`](kantian.py) | `KantianEngine` | Could everyone act this way without contradiction? |
| [`utilitarian.py`](utilitarian.py) | `UtilitarianEngine` | Does the action produce net good consequences? |
| [`aristotelian.py`](aristotelian.py) | `AristotelianEngine` | Does the action express a stable, flourishing character? |
| [`contractualist.py`](contractualist.py) | `ContractualistEngine` | Could reasonable people reject a rule permitting this? |
| [`rossian.py`](rossian.py) | `RossianEngine` | How do the prima facie duties balance in this context? |
| [`nietzschean.py`](nietzschean.py) | `NietzscheanEngine` | Does it express strength and life-affirmation, or resentment and weakness? |
| [`ethics_of_care.py`](ethics_of_care.py) | `EthicsOfCareEngine` | Does it attend to concrete needs and sustain relationships? |
| [`rawlsian.py`](rawlsian.py) | `RawlsianEngine` | Would it be just from behind a veil of ignorance? |

Run all eight through `MoralEngineRunner` in [`../runner.py`](../runner.py). The
runner's registry order is the order the demo and comparison tables use; keep it when
adding a tradition.
