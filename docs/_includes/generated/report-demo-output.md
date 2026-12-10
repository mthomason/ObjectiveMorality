```text
=== Summary text ===
Evaluation report: vaccine_share
Schema: 1
Action: During a vaccine shortage, a nurse shares a small part of the clinic's surplus
        doses with a neighboring elder-care home without authorization.
Profile: 4 engines: Kantian, Confucian, Stoic, Ubuntu
Supplied premises: 16

Status: 3 determined, 1 undetermined.

Verdicts:
  Kantian: Permissible From Duty - Neither required nor forbidden; the reported motive
           is duty. The engine records the motive, not a full verdict of moral worth.
  Stoic: Appropriate Action - An appropriate action (kathēkon) that fits nature but is
         not yet a virtuous right action: the report lacks reservation or the sage's
         perfect understanding
  Ubuntu: Harmonious - Promotes shared identity grounded on good-will, without denying
          anyone's standing or harming members' flourishing

Undetermined (not a neutral verdict):
  Confucian: not a verdict - missing: confucian.humane_concern, confucian.ritual_fit,
             confucian.rightness_over_advantage, confucian.filial_conduct,
             confucian.care_order

Comparison projection: GOOD - Ubuntu; NEUTRAL - Kantian, Stoic
Caveat: The GOOD/BAD/NEUTRAL core is a lossy comparison projection of each tradition's
        own verdict. Equal core values do not show that engines agree, and different
        core values do not show that one engine is wrong. The authoritative verdict is
        the engine's own verdict.
Divergence notes:
  - Projected core values differ across 2 groups: GOOD - Ubuntu; NEUTRAL - Kantian,
    Stoic. The projection is lossy, and the traditions may be answering different
    questions.
  - 1 engine(s) are undetermined and excluded from the projection comparison: Confucian.

Engine: 0.7.0 (revision 461ad26d041af65fdbc58f17d7351263ae61bdf9d40f7ad37cfebf68af03b138; built-in sources only; not an authentication signature)

=== Full text ===
Evaluation report: vaccine_share
Schema: 1
Action: During a vaccine shortage, a nurse shares a small part of the clinic's surplus
        doses with a neighboring elder-care home without authorization.
Profile: 4 engines: Kantian, Confucian, Stoic, Ubuntu
Supplied premises: 16

Status: 3 determined, 1 undetermined.

Verdicts:
  Kantian: Permissible From Duty - Neither required nor forbidden; the reported motive
           is duty. The engine records the motive, not a full verdict of moral worth.
  Stoic: Appropriate Action - An appropriate action (kathēkon) that fits nature but is
         not yet a virtuous right action: the report lacks reservation or the sage's
         perfect understanding
  Ubuntu: Harmonious - Promotes shared identity grounded on good-will, without denying
          anyone's standing or harming members' flourishing

Undetermined (not a neutral verdict):
  Confucian: not a verdict - missing: confucian.humane_concern, confucian.ritual_fit,
             confucian.rightness_over_advantage, confucian.filial_conduct,
             confucian.care_order

Comparison projection: GOOD - Ubuntu; NEUTRAL - Kantian, Stoic
Caveat: The GOOD/BAD/NEUTRAL core is a lossy comparison projection of each tradition's
        own verdict. Equal core values do not show that engines agree, and different
        core values do not show that one engine is wrong. The authoritative verdict is
        the engine's own verdict.
Divergence notes:
  - Projected core values differ across 2 groups: GOOD - Ubuntu; NEUTRAL - Kantian,
    Stoic. The projection is lossy, and the traditions may be answering different
    questions.
  - 1 engine(s) are undetermined and excluded from the projection comparison: Confucian.

Supplied premises:
  kantian.maxim_fails_conception = false (source: supplied)
  kantian.maxim_fails_will = false (source: supplied)
  kantian.omission_fails_conception = false (source: supplied)
  kantian.humanity_used_merely_as_means = false (source: supplied)
  kantian.humanity_end_adopted = true (source: supplied)
  kantian.motive = DUTY (source: supplied)
  stoic.action_within_control = true (source: supplied)
  stoic.value_judgment = CORRECT (source: supplied)
  stoic.selection = PREFERRED_ACCORDING_TO_NATURE (source: supplied)
  stoic.reservation = false (source: supplied)
  stoic.perfect_understanding = false (source: supplied)
  stoic.concern = INCLUDES_ALL_AFFECTED (source: supplied)
  ubuntu.shared_identity_effect = STRENGTHENS (source: supplied)
  ubuntu.goodwill_effect = STRENGTHENS (source: supplied)
  ubuntu.persons_recognized = true (source: supplied)
  ubuntu.flourishing_effect = SUPPORTS (source: supplied)

Engine detail:
  Kantian (kantian; contract 2; canonical: yes)
    Implementation: morals.philosophy.traditions.kantian:CorrectedKantianEngine
    Declared premises: kantian.maxim_fails_conception, kantian.maxim_fails_will,
                       kantian.omission_fails_conception,
                       kantian.humanity_used_merely_as_means,
                       kantian.humanity_end_adopted, kantian.motive
    Status: determined
    Verdict: Permissible From Duty [PERMISSIBLE_FROM_DUTY] (KantianMoralVerdict)
    Meaning: Neither required nor forbidden; the reported motive is duty. The engine
             records the motive, not a full verdict of moral worth.
    Core projection: NEUTRAL (lossy)
  Confucian (confucian; contract 1; canonical: yes)
    Implementation: morals.philosophy.traditions.confucian:ConfucianEngine
    Declared premises: confucian.humane_concern, confucian.ritual_fit,
                       confucian.rightness_over_advantage, confucian.filial_conduct,
                       confucian.care_order
    Status: undetermined (not a verdict)
    Unresolved: missing: confucian.humane_concern, confucian.ritual_fit,
                confucian.rightness_over_advantage, confucian.filial_conduct,
                confucian.care_order
  Stoic (stoic; contract 2; canonical: yes)
    Implementation: morals.philosophy.traditions.stoic:StoicEngine
    Declared premises: stoic.action_within_control, stoic.value_judgment,
                       stoic.selection, stoic.reservation, stoic.perfect_understanding,
                       stoic.concern
    Status: determined
    Verdict: Appropriate Action [APPROPRIATE_ACTION] (StoicMoralValue)
    Meaning: An appropriate action (kathēkon) that fits nature but is not yet a virtuous
             right action: the report lacks reservation or the sage's perfect
             understanding
    Core projection: NEUTRAL (lossy)
  Ubuntu (ubuntu; contract 1; canonical: yes)
    Implementation: morals.philosophy.traditions.ubuntu:UbuntuEngine
    Declared premises: ubuntu.shared_identity_effect, ubuntu.goodwill_effect,
                       ubuntu.persons_recognized, ubuntu.flourishing_effect
    Status: determined
    Verdict: Harmonious [HARMONIOUS] (UbuntuMoralValue)
    Meaning: Promotes shared identity grounded on good-will, without denying anyone's
             standing or harming members' flourishing
    Core projection: GOOD (lossy)

Consistency scope: 0 of 4 checks ran; 4 skipped.
  - kantian_contractualist_divergence: engine_not_selected (contractualist)
  - utilitarian_rawlsian_tension: engine_not_selected (utilitarian)
  - virtue_care_divergence: engine_not_selected (aristotelian)
  - rossian_uncertainty: engine_not_selected (rossian)
Consistency notes: none.

Engine: 0.7.0 (revision 461ad26d041af65fdbc58f17d7351263ae61bdf9d40f7ad37cfebf68af03b138; built-in sources only; not an authentication signature)

=== Markdown (summary) ===
## Evaluation report: vaccine_share

- **Action:** During a vaccine shortage, a nurse shares a small part of the clinic's surplus doses with a neighboring elder-care home without authorization.
- **Profile:** 4 engines: Kantian, Confucian, Stoic, Ubuntu
- **Supplied premises:** 16
- **Status:** 3 determined, 1 undetermined

### Verdicts

| Engine | Status | Authoritative verdict | Meaning or unresolved premises |
| --- | --- | --- | --- |
| Kantian | determined | Permissible From Duty | Neither required nor forbidden; the reported motive is duty. The engine records the motive, not a full verdict of moral worth. |
| Confucian | undetermined | Not a verdict | missing: confucian.humane_concern, confucian.ritual_fit, confucian.rightness_over_advantage, confucian.filial_conduct, confucian.care_order |
| Stoic | determined | Appropriate Action | An appropriate action (kathēkon) that fits nature but is not yet a virtuous right action: the report lacks reservation or the sage's perfect understanding |
| Ubuntu | determined | Harmonious | Promotes shared identity grounded on good-will, without denying anyone's standing or harming members' flourishing |

**Comparison projection:** GOOD - Ubuntu; NEUTRAL - Kantian, Stoic

> The GOOD/BAD/NEUTRAL core is a lossy comparison projection of each tradition's own verdict. Equal core values do not show that engines agree, and different core values do not show that one engine is wrong. The authoritative verdict is the engine's own verdict.

### Divergence notes

- Projected core values differ across 2 groups: GOOD - Ubuntu; NEUTRAL - Kantian, Stoic. The projection is lossy, and the traditions may be answering different questions.
- 1 engine(s) are undetermined and excluded from the projection comparison: Confucian.

_Engine 0.7.0, revision `461ad26d041af65fdbc58f17d7351263ae61bdf9d40f7ad37cfebf68af03b138`; built-in sources only, not an authentication signature._

=== JSON ===
{
  "schema_version": "1",
  "document": "evaluation-report",
  "case": {
    "label": "vaccine_share",
    "action": "During a vaccine shortage, a nurse shares a small part of the clinic's surplus doses with a neighboring elder-care home without authorization.",
    "premises": [
      {
        "key": "kantian.maxim_fails_conception",
        "title": "Maxim fails contradiction in conception",
        "kind": "exact",
        "source": "supplied",
        "value": false
      },
      {
        "key": "kantian.maxim_fails_will",
        "title": "Maxim fails contradiction in will",
        "kind": "exact",
        "source": "supplied",
        "value": false
      },
      {
        "key": "kantian.omission_fails_conception",
        "title": "Omission fails contradiction in conception",
        "kind": "exact",
        "source": "supplied",
        "value": false
      },
      {
        "key": "kantian.humanity_used_merely_as_means",
        "title": "Humanity used merely as a means",
        "kind": "exact",
        "source": "supplied",
        "value": false
      },
      {
        "key": "kantian.humanity_end_adopted",
        "title": "Humanity's ends adopted",
        "kind": "exact",
        "source": "supplied",
        "value": true
      },
      {
        "key": "kantian.motive",
        "title": "Motive",
        "kind": "exact",
        "source": "supplied",
        "value": "DUTY"
      },
      {
        "key": "stoic.action_within_control",
        "title": "Action within the agent's control",
        "kind": "exact",
        "source": "supplied",
        "value": true
      },
      {
        "key": "stoic.value_judgment",
        "title": "Value judgment about the indifferent",
        "kind": "exact",
        "source": "supplied",
        "value": "CORRECT"
      },
      {
        "key": "stoic.selection",
        "title": "Selection among indifferents",
        "kind": "exact",
        "source": "supplied",
        "value": "PREFERRED_ACCORDING_TO_NATURE"
      },
      {
        "key": "stoic.reservation",
        "title": "Selection with reservation",
        "kind": "exact",
        "source": "supplied",
        "value": false
      },
      {
        "key": "stoic.perfect_understanding",
        "title": "The sage's perfect understanding",
        "kind": "exact",
        "source": "supplied",
        "value": false
      },
      {
        "key": "stoic.concern",
        "title": "Scope of concern for affected people",
        "kind": "exact",
        "source": "supplied",
        "value": "INCLUDES_ALL_AFFECTED"
      },
      {
        "key": "ubuntu.shared_identity_effect",
        "title": "Effect on shared identity",
        "kind": "exact",
        "source": "supplied",
        "value": "STRENGTHENS"
      },
      {
        "key": "ubuntu.goodwill_effect",
        "title": "Effect on good-will",
        "kind": "exact",
        "source": "supplied",
        "value": "STRENGTHENS"
      },
      {
        "key": "ubuntu.persons_recognized",
        "title": "Persons are recognized",
        "kind": "exact",
        "source": "supplied",
        "value": true
      },
      {
        "key": "ubuntu.flourishing_effect",
        "title": "Effect on flourishing within community",
        "kind": "exact",
        "source": "supplied",
        "value": "SUPPORTS"
      }
    ]
  },
  "profile": {
    "contract_version": "1",
    "engine_ids": [
      "kantian",
      "confucian",
      "stoic",
      "ubuntu"
    ],
    "premise_keys": [
      "kantian.maxim_fails_conception",
      "kantian.maxim_fails_will",
      "kantian.omission_fails_conception",
      "kantian.humanity_used_merely_as_means",
      "kantian.humanity_end_adopted",
      "kantian.motive",
      "confucian.humane_concern",
      "confucian.ritual_fit",
      "confucian.rightness_over_advantage",
      "confucian.filial_conduct",
      "confucian.care_order",
      "stoic.action_within_control",
      "stoic.value_judgment",
      "stoic.selection",
      "stoic.reservation",
      "stoic.perfect_understanding",
      "stoic.concern",
      "ubuntu.shared_identity_effect",
      "ubuntu.goodwill_effect",
      "ubuntu.persons_recognized",
      "ubuntu.flourishing_effect"
    ]
  },
  "summary": {
    "total": 4,
    "determined": 3,
    "undetermined": 1
  },
  "engines": [
    {
      "engine_id": "kantian",
      "display_name": "Kantian",
      "contract_version": "2",
      "implementation_id": "morals.philosophy.traditions.kantian:CorrectedKantianEngine",
      "canonical": true,
      "status": "determined",
      "premises": [
        "kantian.maxim_fails_conception",
        "kantian.maxim_fails_will",
        "kantian.omission_fails_conception",
        "kantian.humanity_used_merely_as_means",
        "kantian.humanity_end_adopted",
        "kantian.motive"
      ],
      "verdict": {
        "label": "Permissible From Duty",
        "member": "PERMISSIBLE_FROM_DUTY",
        "verdict_type": "KantianMoralVerdict",
        "quality": "Neither required nor forbidden; the reported motive is duty. The engine records the motive, not a full verdict of moral worth."
      },
      "core_projection": "NEUTRAL"
    },
    {
      "engine_id": "confucian",
      "display_name": "Confucian",
      "contract_version": "1",
      "implementation_id": "morals.philosophy.traditions.confucian:ConfucianEngine",
      "canonical": true,
      "status": "undetermined",
      "premises": [
        "confucian.humane_concern",
        "confucian.ritual_fit",
        "confucian.rightness_over_advantage",
        "confucian.filial_conduct",
        "confucian.care_order"
      ],
      "missing": [
        "confucian.humane_concern",
        "confucian.ritual_fit",
        "confucian.rightness_over_advantage",
        "confucian.filial_conduct",
        "confucian.care_order"
      ],
      "constrained": [],
      "inapplicable": []
    },
    {
      "engine_id": "stoic",
      "display_name": "Stoic",
      "contract_version": "2",
      "implementation_id": "morals.philosophy.traditions.stoic:StoicEngine",
      "canonical": true,
      "status": "determined",
      "premises": [
        "stoic.action_within_control",
        "stoic.value_judgment",
        "stoic.selection",
        "stoic.reservation",
        "stoic.perfect_understanding",
        "stoic.concern"
      ],
      "verdict": {
        "label": "Appropriate Action",
        "member": "APPROPRIATE_ACTION",
        "verdict_type": "StoicMoralValue",
        "quality": "An appropriate action (kathēkon) that fits nature but is not yet a virtuous right action: the report lacks reservation or the sage's perfect understanding"
      },
      "core_projection": "NEUTRAL"
    },
    {
      "engine_id": "ubuntu",
      "display_name": "Ubuntu",
      "contract_version": "1",
      "implementation_id": "morals.philosophy.traditions.ubuntu:UbuntuEngine",
      "canonical": true,
      "status": "determined",
      "premises": [
        "ubuntu.shared_identity_effect",
        "ubuntu.goodwill_effect",
        "ubuntu.persons_recognized",
        "ubuntu.flourishing_effect"
      ],
      "verdict": {
        "label": "Harmonious",
        "member": "HARMONIOUS",
        "verdict_type": "UbuntuMoralValue",
        "quality": "Promotes shared identity grounded on good-will, without denying anyone's standing or harming members' flourishing"
      },
      "core_projection": "GOOD"
    }
  ],
  "projection": {
    "scale": "GOOD/BAD/NEUTRAL",
    "groups": [
      {
        "core": "GOOD",
        "engines": [
          "Ubuntu"
        ]
      },
      {
        "core": "NEUTRAL",
        "engines": [
          "Kantian",
          "Stoic"
        ]
      }
    ],
    "caveat": "The GOOD/BAD/NEUTRAL core is a lossy comparison projection of each tradition's own verdict. Equal core values do not show that engines agree, and different core values do not show that one engine is wrong. The authoritative verdict is the engine's own verdict."
  },
  "divergence_notes": [
    "Projected core values differ across 2 groups: GOOD - Ubuntu; NEUTRAL - Kantian, Stoic. The projection is lossy, and the traditions may be answering different questions.",
    "1 engine(s) are undetermined and excluded from the projection comparison: Confucian."
  ],
  "consistency": {
    "checks_run": [],
    "checks_skipped": [
      {
        "check_id": "kantian_contractualist_divergence",
        "reason": "engine_not_selected",
        "detail": "contractualist"
      },
      {
        "check_id": "utilitarian_rawlsian_tension",
        "reason": "engine_not_selected",
        "detail": "utilitarian"
      },
      {
        "check_id": "virtue_care_divergence",
        "reason": "engine_not_selected",
        "detail": "aristotelian"
      },
      {
        "check_id": "rossian_uncertainty",
        "reason": "engine_not_selected",
        "detail": "rossian"
      }
    ],
    "notes": []
  },
  "engine": {
    "version": "0.7.0",
    "revision": "461ad26d041af65fdbc58f17d7351263ae61bdf9d40f7ad37cfebf68af03b138",
    "revision_scope": "builtin_engine_sources_only",
    "revision_authentication": false,
    "premise_contract_version": "1"
  }
}
```
