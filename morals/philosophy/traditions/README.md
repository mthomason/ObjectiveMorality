# One tradition per file

Each module contains one ethical tradition's engine. The question in the right-hand
column is the question the engine's `assess_case` method answers. The first eight
rows are the corrected classical engines; the remaining twenty are first-pass
expansion traditions. The order is the public profile order in
[`../canonical.py`](../canonical.py).

| File | Engine | The question it asks |
|---|---|---|
| [`kantian.py`](kantian.py) | `CorrectedKantianEngine` | Could everyone act on this maxim without contradiction? |
| [`utilitarian.py`](utilitarian.py) | `UtilitarianEngine` | Does the act maximize net good among the feasible alternatives? |
| [`aristotelian.py`](aristotelian.py) | `CorrectedAristotelianEngine` | Does the action express a stable, flourishing character? |
| [`contractualist.py`](contractualist.py) | `ContractualistEngine` | Could any person with standing reasonably reject the principle? |
| [`rossian.py`](rossian.py) | `CorrectedRossianEngine` | How do the prima facie duties balance? |
| [`nietzschean.py`](nietzschean.py) | `NietzscheanDiagnosticEngine` | Does the action express a noble valuation or ressentiment? |
| [`ethics_of_care.py`](ethics_of_care.py) | `EthicsOfCareEngine` | Does it respond to a particular cared-for person's need? |
| [`rawlsian.py`](rawlsian.py) | `RawlsianJusticeAsFairnessEngine` | Does the basic structure satisfy the two principles of justice? |
| [`buddhist.py`](buddhist.py) | `BuddhistEngine` | Does the action arise from a skillful intention and avoid foreseeable harm? |
| [`confucian.py`](confucian.py) | `ConfucianEngine` | Does the action express humane concern in fitting ritual and role form? |
| [`mohist.py`](mohist.py) | `MohistEngine` | Does the action express inclusive care and promote benefit for all? |
| [`natural_law.py`](natural_law.py) | `NaturalLawEngine` | Is the act's object, intention, and circumstances ordered to basic human goods? |
| [`stoic.py`](stoic.py) | `StoicEngine` | Does the action use an indifferent rightly, with reservation and concern for others? |
| [`ubuntu.py`](ubuntu.py) | `UbuntuEngine` | Does the action promote shared identity grounded in good-will? |
| [`divine_command.py`](divine_command.py) | `DivineCommandEngine` | Does an authoritative, love-consistent divine command require or forbid this act? |
| [`existentialist.py`](existentialist.py) | `ExistentialistEngine` | Does the mode affirm freedom, or deny it in bad faith? |
| [`islamic_ethics.py`](islamic_ethics.py) | `AshariEngine` | Does a definitive revealed command or prohibition settle the act? |
| [`jewish_ethics.py`](jewish_ethics.py) | `MaimonideanEngine` | Does the act serve the Law's twofold perfection of body and soul? |
| [`bhagavad_gita.py`](bhagavad_gita.py) | `BhagavadGitaEngine` | Does the agent perform their own dharma with detachment? |
| [`jain.py`](jain.py) | `JainEngine` | Is the harm intended, foreseen, or avoidable under care? |
| [`daoist.py`](daoist.py) | `DaoistEngine` | Does the agent respond without forcing, with the situation's grain? |
| [`pragmatist.py`](pragmatist.py) | `PragmatistEngine` | Is the act a warranted, experimental response to a problematic situation? |
| [`capabilities.py`](capabilities.py) | `CapabilitiesEngine` | Is every affected person at or above the central-capability threshold? |
| [`rights_based.py`](rights_based.py) | `RightsEngine` | Is the asserted claim-right fulfilled and no claim-right infringed? |
| [`discourse_ethics.py`](discourse_ethics.py) | `DiscourseEthicsEngine` | Could all affected accept the norm under valid discourse conditions? |
| [`moral_sentimentalism.py`](moral_sentimentalism.py) | `MoralSentimentalismEngine` | Would a corrected common point of view approve the trait? |
| [`environmental_ethics.py`](environmental_ethics.py) | `EnvironmentalEngine` | Does the act preserve the land community's integrity, stability, and beauty? |
| [`epicurean.py`](epicurean.py) | `EpicureanEngine` | Does the choice tend to the agent's tranquil, pain-free life? |

All twenty-eight run through `MoralEngineRunner` in [`../runner.py`](../runner.py).
The registry order in [`../canonical.py`](../canonical.py) is the order the CLI, the
demo, and the generated inventories use; keep it when adding a tradition. The
published first-pass class names remain as aliases to the canonical classes; they
are not second rules. Each module's `EngineContract` records its evaluand, question,
maturity, and public sources, and the one-line question above is a reading aid, not
a substitute for the contract.
