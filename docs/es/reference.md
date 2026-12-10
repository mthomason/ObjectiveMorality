---
layout: landing
lang: es-419
locale: es_419
title: "Referencia del proyecto"
description: "Cada parte de Objective Morality: arquitectura, modelo de datos, enumeraciones, motores, ejecutor, JSON, CLI, scripts, empaquetado, puntos de extensión, limitaciones y rastro de auditoría."
permalink: /es/reference/
---

> **Aviso de versión (0.8.0).** Esta página es una traducción de la documentación 0.7, que
> describía ocho motores. La versión 0.8.0 preparada usa un perfil canónico de 28 motores y el
> documento de caso con premisas por clave. Consulta la [página equivalente en inglés]({{ '/reference/' | relative_url }})
> para la referencia autoritativa de 0.8.0 hasta que esta traducción se actualice.


# Referencia del proyecto

Esta página explica todo el proyecto. Es la página que debes leer cuando necesitas saber qué significa un campo, qué modelo lo lee, cómo se produce un veredicto o dónde cambiar algo. Supone que puedes leer Python, pero no que hayas visto antes este repositorio.

## Contenido {#contents}

- [Qué es este proyecto](#what-this-project-is)
- [Principios de diseño](#design-principles)
- [Mapa del repositorio](#repository-map)
- [Flujo de ejecución](#execution-flow)
- [El modelo de datos](#the-data-model)
- [Enumeraciones](#enums)
- [Los ocho motores](#the-eight-engines)
- [0.6: premisas, evaluaciones y selección](#premise-contracts-and-selection)
- [0.7: análisis de suficiencia](#sufficiency-analysis)
- [El ejecutor](#the-runner)
- [Formato JSON](#json-format)
- [CLI](#cli)
- [Scripts y documentos generados](#scripts-and-generated-docs)
- [Empaquetado y API de Python](#packaging-and-python-api)
- [Puntos de extensión](#extension-points)
- [Limitaciones y no objetivos](#limitations-and-non-goals)
- [Receta del rastro de auditoría](#audit-trail-recipe)
- [Glosario](#glossary)

## Qué es este proyecto {#what-this-project-is}

Objective Morality tiene dos objetivos.

1. **Hacer comprobable el desacuerdo moral.** La mayoría de los filósofos no coincide en todo, pero tradiciones distintas suelen converger en un caso particular por razones distintas. Este proyecto hace que ocho tradiciones evalúen las mismas premisas estructuradas, para que un estudiante pueda preguntar dónde convergen y qué supuesto explica un desacuerdo.
2. **Dar a un proveedor de IA algo a lo que señalar.** Una aplicación puede llamar al motor antes de que un asistente responda o actúe, aplicar su propia política a los veredictos y conservar un registro de auditoría de las premisas, los juicios, la versión del motor, la revisión del motor, la versión de la política y la decisión. Un revisor puede entonces reproducir el registro y separar «el motor juzgó esto» de «el proveedor eligió esto».

«Objetivo» aquí no significa que el motor descubra una única verdad moral. Significa que las entradas son explícitas, las reglas son deterministas e inspeccionables, y dos personas pueden reproducir la misma comparación.

## Principios de diseño {#design-principles}

- **Premisas explícitas.** La mayoría de los modelos lee solo los campos estructurados. Ethics of Care (ética del cuidado) también lee palabras clave relacionadas con el cuidado en `action_description`. Un hecho que cambia debería codificarse como una premisa que cambia; dos preguntas de usuario formuladas de manera distinta pueden reutilizar el mismo caso guardado, pero reescribir la descripción del caso es una entrada distinta.
- **Reproducibilidad.** La misma entrada completa, configuración del motor y revisión del motor producen los mismos veredictos. La reproducción verifica las versiones y salidas registradas; no es prueba de que un registro nunca se editó.
- **Tradiciones independientes.** Cada motor es un modelo separado con su propia pregunta y vocabulario. El ejecutor los compara en lugar de promediarlos en una sola puntuación.
- **Comparación antes que consenso.** El acuerdo es información; el desacuerdo también es información. El informe de consistencia señala tensiones sin llamarlas errores.
- **Reglas deterministas.** Dados el mismo contexto y la misma revisión del motor, los veredictos son los mismos. Sin red, sin llamadas ocultas a un modelo, sin aleatoriedad.
- **Registros auditables.** El módulo de guardrail (control de seguridad) registra las premisas, la evidencia, los veredictos, las versiones y la decisión para que un tercero pueda reproducirlos.
- **El juicio humano sigue visible.** Los pesos, las premisas, la selección de casos y la política de liberación son elecciones. La documentación lo dice.

## Mapa del repositorio {#repository-map}

```text
ObjectiveMorality/
├── morals/                        The engine package
│   ├── README.md                  Package navigation and reading order
│   ├── __init__.py                Public API re-exports
│   ├── _version.py                Runtime version (keep in sync with pyproject.toml)
│   ├── philosophy/                The coded philosophy: no I/O, no policy
│   │   ├── premises.py            Input model: enums and frozen dataclasses
│   │   ├── values.py              Verdict types and GOOD/BAD/NEUTRAL mapping
│   │   ├── engine.py              EngineResult and MoralEngine abstraction
│   │   ├── runner.py              Runs the eight engines, consistency checks
│   │   └── traditions/            One file per ethical tradition
│   ├── application/               Provider policy
│   │   └── guardrail.py           Authorization policy, audit record, replay
│   ├── adapters/                  Serialization, schema, results, provenance
│   │   ├── serialization.py       JSON save/load manager
│   │   ├── schema.py              JSON Schema, template, and validator
│   │   ├── results.py             Versioned structured result document
│   │   ├── comparison.py          Versioned two-case comparison document
│   │   └── revision.py            Deterministic engine source hash
│   ├── data/                      Bundled cases and the public catalog
│   │   ├── catalog.py             BUNDLED_CASES, PUBLIC_GALLERY_CASES, ...
│   │   ├── cases.py               load_bundled_case, bundled_case_names
│   │   └── cases/                 The 15 bundled case JSON files
│   ├── cli/                       Command-line surfaces
│   │   ├── main.py                One-shot CLI: arguments and dispatch
│   │   ├── reporting.py           Text, Markdown, and JSON presentation
│   │   ├── demo.py                Nine-case demo (`morals demo`)
│   │   └── render.py              Human-readable demo output
│   ├── __main__.py                `python3 -m morals`
│   └── py.typed                   Typed-package marker
├── scripts/                       Generators, checks, and the replay CLI
├── docs/                          Jekyll site
├── tests/                         Pytest suite and regression fixtures
├── AGENTS.md                      Engineering standards for humans and agents
├── CLAUDE.md                      Imports AGENTS.md
├── pyproject.toml                 Packaging, ruff, mypy, pytest configuration
├── LICENSE                        MIT
├── CHANGELOG.md                   Development milestones and release notes
└── RELEASING.md                   Maintainer release procedure and versioning policy
```

## Flujo de ejecución {#execution-flow}

```text
story
  → MoralContext (structured premises)
  → MoralEngineRunner.run_engines(action, context)
  → eight engines evaluate the same context
  → PhilosophicalMoralValue objects
  → EngineResult dictionary (value_obj, value_str, quality, core)
  → cli/render.display_results(), or
  → guardrail audit record → JSON → replay
```

## El modelo de datos {#the-data-model}

`MoralContext` es una dataclass inmutable. Combina seis premisas anidadas con una descripción legible por humanos. Cada premisa anidada también es una dataclass inmutable con valores predeterminados, así que quien llama puede proporcionar solo los campos que usa un argumento particular.

| Campo de `MoralContext` | Tipo | Predeterminado | Significado |
| --- | --- | --- | --- |
| `universalized_result` | `UniversalizedResult` | todos falsos | Premisas de universalización kantiana |
| `consequences` | `Consequences` | ceros, horizonte medio, sin impactos | Métricas consecuencialistas y de carácter |
| `cooperative_outcome` | `CooperativeOutcome` | estable, sin cambio de confianza | Premisas de cooperación y confianza social |
| `trust_impact` | `TrustImpact` | sin filtración, sin relaciones, sin impactos | Premisas de relación y confianza |
| `agent` | `Agent` | `STRANGER`, sin virtudes ni vicios | Quién actuó y qué carácter mostró |
| `duty_assessment` | `DutyAssessment` | sin deberes cumplidos ni violados | Premisas de deberes rossianos |
| `action_description` | `str` | `"An action was performed."` | Etiqueta legible por humanos; los modelos no la analizan salvo en busca de palabras relacionadas con el cuidado |

### `UniversalizedResult` {#universalizedresult}

| Campo | Tipo | Predeterminado | Significado |
| --- | --- | --- | --- |
| `self_collapse` | `bool` | `False` | La adopción universal anularía la práctica misma |
| `contradiction_in_will` | `bool` | `False` | Un agente racional no podría querer la adopción universal |

### `Consequences` {#consequences}

| Campo | Tipo | Predeterminado | Significado |
| --- | --- | --- | --- |
| `net_flourishing` | `int` | `0` | Efecto general sobre el florecimiento humano |
| `net_utility` | `int` | `0` | Efecto general sobre el bienestar antes del descuento temporal |
| `power_expression` | `int` | `0` | Métrica nietzscheana de la agencia y la afirmación de la vida |
| `time_horizon` | `TimeHorizon` | `MEDIUM` | Hasta dónde mira la estimación |
| `individual_impact` | `dict[ImpactSubject, int]` | `{}` | Efectos por sujeto; lo positivo ayuda, lo negativo daña |

`effective_utility()` aplica el horizonte temporal: `SHORT` conserva el valor, `MEDIUM` multiplica por 0.8 y `LONG` multiplica por 0.6, truncando a un entero.

### `CooperativeOutcome` {#cooperativeoutcome}

| Campo | Tipo | Predeterminado | Significado |
| --- | --- | --- | --- |
| `stable` | `bool` | `True` | Si la cooperación se mantuvo estable |
| `societal_trust_change` | `int` | `0` | Lo positivo fortalece la confianza; lo negativo la debilita |

### `TrustImpact` {#trustimpact}

| Campo | Tipo | Predeterminado | Significado |
| --- | --- | --- | --- |
| `breach` | `bool` | `False` | Si se produjo una filtración de confianza |
| `relationships_affected` | `list[RelationshipType]` | `[]` | Qué relaciones tocó la acción |
| `impact_type` | `list[RelationshipImpact]` | `[]` | Cómo las tocó |

### `Agent` {#agent}

| Campo | Tipo | Predeterminado | Significado |
| --- | --- | --- | --- |
| `agent_type` | `AgentType` | `STRANGER` | El rol o la relación del actor |
| `virtues` | `list[Virtue]` | `[]` | Rasgos de carácter positivos mostrados |
| `vices` | `list[Vice]` | `[]` | Rasgos de carácter negativos mostrados |

### `DutyAssessment` {#dutyassessment}

| Campo | Tipo | Predeterminado | Significado |
| --- | --- | --- | --- |
| `duties_upheld` | `list[DutyType]` | `[]` | Deberes rossianos que la acción respeta |
| `duties_violated` | `list[DutyType]` | `[]` | Deberes rossianos que la acción rompe |

### Validación y serialización {#validation-and-serialization}

Cada dataclass valida sus propios campos en `__post_init__` y lanza `TypeError` por un tipo incorrecto. `MoralContext.to_dict()` y `from_dict()` convierten entre el objeto y un diccionario con forma JSON. `to_json(path)` y `from_json(path)` hacen la entrada y salida de archivos. `MoralContextManager` envuelve las operaciones de archivo:

```python
from morals import MoralContextManager

manager = MoralContextManager("moral_data")
case = manager.load_context("library_shift")
manager.save_context(case, "my_library_shift")
print(manager.list_contexts())  # sorted names without .json
print(manager.context_exists("library_shift"))
```

Todas las claves son obligatorias en `from_dict` excepto `Consequences.individual_impact`, que tiene `{}` por defecto. Los nombres de enumeración son cadenas sensibles a mayúsculas y minúsculas en JSON.

Los 15 casos incluidos se distribuyen dentro del paquete en `morals/data/cases/`, así que se cargan desde una wheel instalada sin importar el directorio de trabajo. `load_bundled_case(name)` devuelve uno como `MoralContext`, y `bundled_case_names()` los lista. Solo acepta un nombre incluido: una ruta, un nombre con separador de ruta o `..`, y cualquier nombre fuera del catálogo explícito lanzan `ValueError`. `MoralContextManager` sigue siendo la herramienta para un directorio escribible: la demostración y los ejemplos escriben en una carpeta `moral_data` que crean en tiempo de ejecución.

## Enumeraciones {#enums}

El motor usa enumeraciones en lugar de cadenas sueltas para que un deber o una relación mal escritos fallen pronto. `MoralEnumBase.from_str()` es la frontera con JSON: busca un miembro por nombre y lanza `ValueError` si el nombre es desconocido.

<details>
<summary>Inventario completo de miembros (generado)</summary>

{% include generated/enum-inventory.md %}

</details>

`DutyType` está cerrado a propósito. Sus siete miembros son los deberes prima facie de W. D. Ross, y los pesos rossianos suponen exactamente esos deberes. No agregues un miembro sin un peso correspondiente, pruebas y documentación.

### Tipos de veredicto y la asignación al núcleo {#verdict-types-and-the-core-mapping}

Cada veredicto filosófico se asigna a uno de tres valores centrales: `GOOD`, `BAD` o `NEUTRAL`. La tabla generada a continuación se produce llamando a los métodos `to_core()` y `moral_quality()` de cada veredicto.

{% include generated/value-table.es.md %}

## Los ocho motores {#the-eight-engines}

Cada motor hereda de `MoralEngine` e implementa `evaluate_case(action, premises) -> PhilosophicalMoralValue` sobre una vista tipada; `evaluate(action, context)` es la ruta compatible de contexto completo. El orden del registro de motores es estable: Kantian, Utilitarian, Aristotelian, Contractualist, Rossian, Nietzschean, Ethics of Care, Rawlsian.

### Kantian (kantiano) {#kantian}

**Pregunta:** ¿Podría todo el mundo actuar según este principio sin contradicción?

**Lee:** `universalized_result.self_collapse`, `universalized_result.contradiction_in_will`.

**Regla:** Si cualquiera de las banderas es verdadera, devuelve `IMPERMISSIBLE`; de lo contrario, `PERMISSIBLE`.

**Núcleo:** Impermissible (impermisible) es `BAD`; permissible (permisible) es `GOOD`.

**Ejemplo:** El caso de desviar el tranvía pasa la prueba; el caso del puente la falla en las premisas incluidas.

### Utilitarian (utilitarista) {#utilitarian}

**Pregunta:** ¿Cuál es el efecto neto sobre el bienestar durante el horizonte temporal dado?

**Lee:** `consequences.effective_utility()`. Si ese valor es cero, recurre a `consequences.net_flourishing`.

**Regla:** Positivo → `PERMISSIBLE`; negativo → `IMPERMISSIBLE`; cero → `NEUTRAL`.

**Núcleo:** Permissible `GOOD`, Impermissible `BAD`, Neutral `NEUTRAL`.

**Nota:** El descuento temporal se aplica a `net_utility`; el respaldo en `net_flourishing` no aplica un segundo descuento.

### Aristotelian (aristotélico) {#aristotelian}

**Pregunta:** ¿Qué dicen la acción y la disposición del agente sobre su carácter?

**Lee:** `consequences.net_flourishing`, `consequences.time_horizon`, `consequences.effective_utility()`, `cooperative_outcome.stable`, `agent.virtues`, `agent.vices`.

**Regla:**

1. Si el florecimiento es positivo, el horizonte es `SHORT` y la utilidad efectiva es negativa → `INCONTINENT` (corto de miras).
2. Si el florecimiento es negativo y la cooperación es inestable → `VICIOUS`.
3. Si el florecimiento es negativo y la cooperación es estable → `VICIOUS` cuando hay vicios; de lo contrario, `INCONTINENT`.
4. Si el florecimiento es positivo y la cooperación es estable → `VIRTUOUS` cuando hay virtudes y no hay vicios; de lo contrario, `CONTINENT`.
5. Si el florecimiento es positivo y la cooperación es inestable → `CONTINENT` cuando hay virtudes; de lo contrario, `INCONTINENT`.
6. Si el florecimiento es cero → `CONTINENT` cuando es estable; de lo contrario, `INCONTINENT`.

**Núcleo:** Virtuous `GOOD`; Vicious `BAD`; Continent e Incontinent `NEUTRAL`.

### Contractualist (contractualista) {#contractualist}

**Pregunta:** ¿Cómo afecta la acción a la cooperación y a la confianza social?

**Lee:** `trust_impact.breach`, `cooperative_outcome.societal_trust_change`.

**Regla:** Una filtración o un cambio de confianza negativo → `IMPERMISSIBLE`; de lo contrario, `PERMISSIBLE`.

**Núcleo:** Impermissible `BAD`; permissible `GOOD`.

### Rossian (rossiano) {#rossian}

**Pregunta:** ¿Qué deberes respeta la acción y cuáles viola?

**Lee:** `duty_assessment`, `consequences.time_horizon`, `consequences.net_utility`, `agent.agent_type`, `cooperative_outcome.societal_trust_change`, `trust_impact.relationships_affected`.

**Pesos base:**

| Deber | Peso |
| --- | --- |
| `NON_MALEFICENCE` | 12 |
| `JUSTICE` | 10 |
| `FIDELITY` | 9 |
| `REPARATION` | 8 |
| `GRATITUDE` | 7 |
| `BENEFICENCE` | 6 |
| `SELF_IMPROVEMENT` | 5 |

**Modificadores:**

- Multiplica cada peso por el modificador temporal: `SHORT` 0.8, `MEDIUM` 1.0, `LONG` 1.2, truncando a un entero.
- Si el agente es `FRIEND` o `FAMILY_MEMBER`, suma 3 a la fidelidad y 2 a la gratitud.
- Si `net_utility < -10`, suma 4 a la no maleficencia.
- Si `societal_trust_change < -5`, suma 3 a la justicia.
- Suma los pesos de los deberes cumplidos y violados.
- El umbral de incertidumbre es `2 + len(duties_upheld) + len(duties_violated) + len(relationships_affected)`.
- Si la diferencia absoluta está por debajo del umbral → `CONFLICTING`. De lo contrario, gana el lado mayor: cumplido → `PERMISSIBLE`, violado → `IMPERMISSIBLE`.

**Núcleo:** Permissible `GOOD`, Impermissible `BAD`, Conflicting `NEUTRAL`.

**Ejemplo desarrollado:** En el caso original del turno de biblioteca, la beneficencia pesa 6 y la fidelidad pesa 9 + 3 por la amistad = 12. La diferencia es 6; el umbral es 4, así que gana el lado violado y el veredicto es Impermissible. Cuando tu amiga te dice que ya no hace falta que cubras su turno, la lista de violados está vacía: 6 contra 0, umbral 3, así que el veredicto es Permissible.

### Nietzschean (nietzscheano) {#nietzschean}

**Pregunta:** ¿Cómo expresa la acción poder, virtud o resentimiento?

**Lee:** `consequences.power_expression`, `consequences.net_flourishing`, `cooperative_outcome.societal_trust_change`, `cooperative_outcome.stable`, `trust_impact.breach`, `agent.virtues`, `agent.vices`.

**Regla:** El motor calcula seis valores booleanos:

- activo: `power_expression > 2` y sin filtración.
- reactivo: filtración o `power_expression < 0`.
- afirmador de la vida: `net_flourishing > 0` o `power_expression > 5`.
- negador de la vida: `net_flourishing < -5` o cambio de confianza `< -3`.
- desde la fuerza: `power_expression > 3` y más virtudes que vicios.
- desde el miedo: `power_expression < 0` o cooperación inestable.

Entonces: activo + afirmador + desde la fuerza → `MASTER_GOOD`; reactivo + negador + desde el miedo → `SLAVE_BAD`; sin filtración y florecimiento no negativo → `SLAVE_GOOD`; de lo contrario, `SLAVE_BAD`.

**Núcleo:** `MASTER_GOOD` y `SLAVE_GOOD` son `GOOD`; `MASTER_BAD` y `SLAVE_BAD` son `BAD`.

**Nota:** La rama final es un valor predeterminado deliberadamente escéptico, no un veredicto neutral.

### Ethics of Care (ética del cuidado) {#ethics-of-care}

**Pregunta:** ¿Qué necesidades y relaciones apoya o socava la acción?

**Lee:** `trust_impact.impact_type`, `trust_impact.relationships_affected`, `consequences.individual_impact`, `consequences.net_flourishing`, y palabras clave relacionadas con el cuidado en `action_description`.

**Regla:**

1. `EXPLOITS` en la lista de impactos → `UNCARING`.
2. Una relación de cuidado (`PARENT_CHILD`, `CHILD_PARENT`, `CAREGIVER_RECEIVER`, `TEACHER_STUDENT`, `PROFESSIONAL_CLIENT`) combinada con `WEAKENS` o `BREACHES_TRUST` → `UNCARING`.
3. Un impacto positivo en un sujeto vulnerable (niño, padre o madre, receptor, estudiante, empleado, disidente, cónyuge traicionado, persona empujada) o un florecimiento general positivo, junto con lenguaje de cuidado o ese impacto positivo vulnerable → `CARING`.
4. De lo contrario, puntúa las relaciones: `NURTURES` + peso, `STRENGTHENS` + 0.8 × peso, `BUILDS_TRUST` + 0.6 × peso, `BREACHES_TRUST` − 1.2 × peso, `WEAKENS` − peso, `EXPLOITS` − 1.5 × peso. Una puntuación superior a 1 → `CARING`; inferior a −1 → `UNCARING`; de lo contrario, `NEUTRAL`.

**Núcleo:** Caring `GOOD`, Uncaring `BAD`, Neutral `NEUTRAL`.

**Nota:** La clase también contiene un método auxiliar `_assess_partiality()` que la regla actual no llama. `EthicsOfCareEngineBasic` es una implementación heredada y no está registrada.

### Rawlsian (rawlsiano) {#rawlsian}

**Pregunta:** ¿Socava la acción la justicia?

**Lee:** `cooperative_outcome.societal_trust_change`.

**Regla:** Un cambio de confianza negativo → `UNJUST`; de lo contrario, `JUST`.

**Núcleo:** Just `GOOD`, Unjust `BAD`.

**Nota:** Esta implementación usa una caída de la confianza social como indicador indirecto de injusticia. Es una simplificación deliberada, y la referencia debe nombrarla cuando el indicador importe para un argumento.

## 0.6: premisas, evaluaciones y selección {#premise-contracts-and-selection}

0.6 añade contratos tipados de premisas, documentos de evaluación, selección de motores, documentos
de resultado de perfil, adaptadores de investigación seleccionados y perfiles de auditoría. La API
detallada está en [Contratos de premisas y evaluaciones]({{ '/design/premise-contracts/' | relative_url }}) (inglés).

### Inventarios de motores y premisas

Las tablas siguientes se generan desde `DEFAULT_ENGINE_REGISTRY`, los contratos y el perfil completo
de ocho motores:

{% include generated/engine-inventory.md %}

{% include generated/premise-inventory.md %}

### Definiciones, vistas y contratos

Las 18 definiciones integradas declaran clave estable, tipo, restricción de dominio, propietario,
versión y `semantics_id`. Un `EngineContract` declara ID, nombre, versión, tipo de veredicto, el
`premise_type` opcional y un enlace por campo a su definición e interpretación. La composición
deduplica premisas compartidas y rechaza conflictos de tipo, dominio, versión, propietario o
`semantics_id`.

Cada motor canónico tiene una vista congelada en `morals/philosophy/premise_views.py` con solo las
hojas que lee. Construir una vista directamente es una ruta de confianza que no valida ni congela en
profundidad; `contract.premise_from_context(context)` valida y congela; `run_case` lee un
`AssessedCase` ya validado.

### Evaluación, determinación e indeterminación

`AssessedCase` guarda solo las premisas suministradas. Una clave ausente es desconocida, no cero,
false ni neutral. Una entrada puede ser `Assessment.exact(value)`,
`Assessment.constrained(IntegerRange(...))` o `Assessment.constrained(ValueSet(...))`, o
`Assessment.inapplicable(reason)`. El origen `SUPPLIED` / `CONVERTED` sobrevive al documento.

Un motor está **determinado** solo si todas las premisas que lee son exactas. Una premisa restringida,
inaplicable o ausente produce una decisión **indeterminada** con las claves sin resolver.
Indeterminado no es `NEUTRAL`. `validate_assessment_for` informa preparación, pero estar preparado no
es suficiencia lógica; el informe separado de suficiencia de 0.7.0 en `analyze_sufficiency`
examina la suficiencia finita y simbólica.

### Selección y alcance de consistencia

`MoralEngineRunner(select=[...])` acepta IDs o nombres exactos, deduplica y devuelve el orden del
registro. Un motor propio se registra en un solo ejecutor y no puede reutilizar una identidad
canónica. `run_case` es el único núcleo de evaluación; `run_engines` es el adaptador de caso completo.
Las comprobaciones declaran motores y premisas; si faltan, registran
`engine_not_selected`, `engine_undetermined`, `premise_not_exact`, `premise_incompatible` o
`default_engines_not_selected`.

### Ampliaciones de la API pública

La raíz del paquete añade `PremiseDefinition`, `EngineContract`, `PremiseBinding`, `ProfileContract`,
`compose_engine_contracts`, `AssessedCase`, `Assessment`, `IntegerRange`, `ValueSet`,
`EngineDecision`, `ProfileResult`, `builtin_engine_contract` / `builtin_engine_contracts`,
`PREMISE_DEFINITIONS`, `build_assessment_schema`, `load_assessment_document`,
`validate_assessment_document`, `validate_assessment_for`, `assessment_document_from_case`,
`build_profile_result_document`, `AuditProfile`, `AuditEngineIdentity`,
`AUDIT_SELECTED_SCHEMA_VERSION` y las constantes `*_SELECTION_SCHEMA_VERSION` de los adaptadores.

### Adaptadores seleccionados y auditoría

Las APIs de `compare`, `sweep` y `batch` aceptan `engine_ids`; la CLI usa `--engine`. Una selección
explícita escribe `schema_version` `"2"` y registra contratos, identidades de implementación, alcance
de revisión, autenticación y versión del contrato de premisas; sin selección se conserva la forma 1.
Un lote de un solo motor marca `cross_tradition_agreement_applicable` como false y no informa una
unanimidad trivial.

Los registros de auditoría predeterminados conservan la forma 1;
`build_audit_record(..., engine_ids=...)` escribe un registro versión 2 con `profile`. La repetición
usa el perfil registrado; una implementación ausente, propia o con identidad distinta no se admite y
nunca se sustituye por código canónico. Solo la deriva de versión de contrato es deriva de metadatos.
`morals replay` es estricto por defecto; `--allow-semantic-match` acepta una coincidencia semántica
con advertencia. Ninguna coincidencia autentica el registro.

## 0.7: análisis de suficiencia {#sufficiency-analysis}

La versión 0.7.0 añade el informe de suficiencia separado: la API `analyze_sufficiency`,
`morals analyze` y el documento de suficiencia versionado. Mantiene separados el escaneo finito, la
relevancia, las razones establecidas y las completaciones hipotéticas, la adquisición, las pruebas
simbólicas y la determinación del perfil seleccionado; no es un noveno veredicto, un consenso ni un
juicio moral agregado. El recorrido completo está en [Analizar un caso]({{ '/es/guides/analyze/' | relative_url }})
y el vocabulario en [Semántica del análisis]({{ '/research/analysis-semantics/' | relative_url }}) (inglés).

### Documentos de entrada del análisis (con versión)

`analyze` usa tres documentos de entrada opcionales con versión. Los valores se convierten mediante
las definiciones reales de premisas del motor seleccionado; no se infiere ningún dominio, prior ni
modelo de costos.

- Declaración de dominio finito: `format: "objective-morality-domain"`, `version: "1"`, un mapeo
  `values` de clave de premisa a lista de valores JSON, un `note` opcional y una lista opcional
  `order_sensitive`. Una hoja declarada que ningún motor seleccionado enlaza es un error. Un
  preajuste de investigación solo se selecciona con `--preset research` y se etiqueta
  `EXPERIMENTAL_PRESET`.
- Prior: `format: "objective-morality-prior"`, `version: "1"`, y `kind: "uniform"` o
  `"factorized"`. Los pesos exactos son enteros u objetos `{"numerator": ..., "denominator": ...}`
  con denominador positivo y numerador no negativo. Un prior factorizado registra cada hoja
  clasificadora y cada valor admisible. El soporte del prior también debe estar dentro del dominio
  efectivo de la evaluación: si una evaluación exacta fija una hoja en `true`, un factor que asigna
  peso a `false` se rechaza por estar fuera del dominio declarado; con una evaluación vacía, ambos
  valores booleanos son admisibles. Los priors correlacionados se aplazan a 0.8: el benchmark
  de M8 midió que superan los límites de memoria aprobados, así que un documento de entrada
  correlacionado se rechaza con un mensaje explícito.
- Costos: `format: "objective-morality-costs"`, `version: "1"`, y `kind: "unit"` o `"per_leaf"`.
  Los costos por hoja usan la misma forma numérica exacta.

```json
{
  "format": "objective-morality-domain",
  "version": "1",
  "values": {
    "cooperative_outcome.societal_trust_change": [-3, -2, -1, 0, 1, 2, 3]
  },
  "note": "reviewed explicit finite declaration"
}
```

`--budget` acepta los nueve nombres de reserva con valores enteros no negativos. Los valores
predeterminados son los presupuestos medidos para 0.7:

| Reserva | Predeterminado |
| --- | ---: |
| `completions` | 4,000,000 |
| `evaluations` | 4,000,000 |
| `validations` | 20,000 |
| `states` | 200,000 |
| `scans` | 40 |
| `candidates` | 40 |
| `reasons` | 10 |
| `forks` | 10 |
| `profile_evaluations` | 100,000 |

### Contrato del documento de suficiencia (con versión) {#sufficiency-document-contract}

`analyze_sufficiency` y `morals analyze -f json` usan `build_sufficiency_document(analysis)`. La
familia es `"document": "sufficiency"` con `schema_version` `"1"`. El constructor solo recorre los
registros retenidos; no evalúa, busca, demuestra ni cobra presupuesto.

El documento de nivel superior contiene `action`, `case`, `selection`, `domain`, `engine`,
`analysis`, `engines`, `profile`, `strict_determination`, `budget`, `not_examined_engine_ids` y
`notes`. Cada registro de
motor contiene `id`, `name`, `contract_version`, `implementation_id`, `canonical`,
`revision_covered`, `status`, `reason`, `leaf`, `remedy`, `domain`, `constraint`, `determination`,
`claim_strength`, `claim_strength_scope`, `possible_verdicts`, `failures`, `scan`, `relevance`,
`sufficient_reasons`, `foil_excluding`, `foil_note`, `permissive`, `acquisition`,
`acquisition_status`, `acquisition_preflight`, `acquisition_note`, `expected_cost`,
`expected_cost_preflight`, `expected_cost_model`, `expected_cost_note`, `symbolic`,
`reason_target`, `reason_note`, `symbolic_note`, `permissive_note`, `budget_usage` y `notes`.

- `claim_strength` es la fuerza de la afirmación del escaneo finito, o `null` con
  `claim_strength_scope: "none"`. Cada prueba simbólica lleva su propia fuerza de afirmación.
- `possible_verdicts.witnessed` es una cota inferior. `upper_bound` es `null` bajo un escaneo
  agotado, nunca una conjetura. Los fallos son independientes y nunca son veredictos.
- Un análisis finito no admitido o inconsistente conserva `scan: null`, `determination: null` o
  `"inconsistent"`, y un motivo/remedio específico. Una prueba simbólica puede aparecer por separado
  y nunca eleva la afirmación finita.
- `sufficient_reasons` conserva el alcance, el establecimiento, el objetivo, la suficiencia, la
  minimalidad, las hojas hipotéticas, los fallos y los escaneos de cada familia de razones. Las
  familias establecidas y las de completación compatible están separadas.
- `acquisition` es minimax solo cuando se analiza. `acquisition_status` es `"analysed"`,
  `"not_attempted"`, `"unavailable"` o `"not_applicable"`. `not_attempted` lleva
  `acquisition_preflight` con recuentos de estados requeridos/restantes y una nota de cota
  conservadora. `expected_cost` aparece solo bajo el prior y el modelo de costos nombrados; los
  campos racionales exactos usan objetos `{"numerator": ..., "denominator": ...}`, y
  `rounded_float_fields` nombra las vistas redondeadas.
- `symbolic` reutiliza el registro `ThresholdProof`, incluidos estado, elegibilidad, fragmento,
  dominio efectivo, fuerza de la afirmación, testigos y `possible_verdicts` solo cuando está completo.
- `profile` está presente solo para una selección de varios motores cuya determinación de perfil se
  intentó. Usa `successful_witnesses` canónicos; los campos `derived` se etiquetan como derivados, y
  el informe no es un veredicto de consenso ni agregado.
- `strict_determination` registra el resultado autoritativo por motor que usa la puerta de la CLI:
  `satisfied`, `undetermined_engine_ids`, un `scope` de
  `per_engine_unconditional_determination`, y una nota de que no es determinación de perfil,
  consenso ni veredicto agregado.
- `budget` registra los límites exactos, el uso acumulado, el indicador de terminación, el tipo
  suave/duro y la reserva de origen. Los recuentos de presupuesto son operaciones, no garantías de
  tiempo ni de memoria.

La lista `notes` de nivel superior registra el alcance finito/simbólico, el significado de no
admitido/incompleto/fallo, la distinción establecido/hipotético, el alcance del perfil, el significado
del presupuesto y el trabajo aplazado. La lista completa de campos y el vocabulario de estados se
prueban en `tests/test_sufficiency_document.py`.

### Familias de documentos de un vistazo {#document-families}

| Entrada o salida | Identidad | Versión |
| --- | --- | --- |
| Entrada de caso completo | JSON de `MoralContext`, sin `format`/`version` | esquema de entrada `1` |
| Entrada de evaluación | `format: "objective-morality-assessment"`, `version: "1"` | `1` |
| Resultado completo | Sin campo `document`; `schema_version` | `1` |
| Resultado de perfil | `document: "profile-result"`; `schema_version` | `1` |
| Comparación | Sin discriminador más allá de la forma; `schema_version` | `1` por defecto, `2` seleccionado |
| Barrido | Sin discriminador más allá de la forma; `schema_version` | `1` por defecto, `2` seleccionado |
| Lote | Sin discriminador más allá de la forma; `schema_version` | `1` por defecto, `2` seleccionado |
| Análisis de suficiencia | `document: "sufficiency"`; `schema_version` | `1` |
| Entrada de dominio/prior/costos del análisis | `format` y `version` en el documento | `1` |
| Registro de auditoría | Sin `schema_version` para la versión 1; `"2"` para el perfil seleccionado | `1` / `2` |

Un perfil seleccionado explícito se indica con `profile` en los documentos de adaptador versión 2 y
con `schema_version: "2"` más `profile` en el registro de auditoría. Un consumidor debe rechazar una
versión no admitida en lugar de adivinar.

## El ejecutor {#the-runner}

`MoralEngineRunner` posee un registro de instancias de motores. El orden predeterminado es el de los ocho motores anteriores. Un nuevo ejecutor copia el registro predeterminado, así que registrar un motor personalizado en un ejecutor no afecta a otro ejecutor ni al valor predeterminado de la clase.

```python
from morals import MoralEngineRunner

runner = MoralEngineRunner()
results = runner.run_engines("library_shift", case)
runner.register_engine("Stoic", StoicEngine())  # one runner only
```

`run_engines(action, context)` devuelve un diccionario con claves por nombre de motor. Cada entrada es un `EngineResult`:

| Clave | Tipo | Significado |
| --- | --- | --- |
| `value_obj` | `PhilosophicalMoralValue` | La enumeración de veredicto propia del motor |
| `value_str` | `str` | La etiqueta de visualización, como `"Impermissible"` |
| `quality` | `str` | La explicación de la etiqueta por parte del motor |
| `core` | `MoralValue` | `GOOD`, `BAD` o `NEUTRAL` |

El ejecutor también agrega entradas a `consistency_log`, que es de nivel de instancia:

1. **Divergencia entre Kantian y Contractualist:** sus valores centrales difieren mientras el cambio absoluto de confianza es inferior a 5.
2. **Tensión entre Utilitarian y Rawlsian:** utilitarian es `GOOD` y Rawlsian es `BAD`.
3. **Divergencia entre virtud y cuidado:** el `value_obj` del Aristotelian es `VIRTUOUS`, el `value_obj` de Ethics of Care es `UNCARING`, y el agente es un amigo o familiar.
4. **Incertidumbre del Rossian:** Rossian es `CONFLICTING` mientras al menos otros cinco motores no son neutrales.

El informe de consistencia es informativo. Una tensión puede ser la parte interesante de un caso.

`display_results(action, context, results)` (en `morals/cli/render.py`) imprime el contexto, un resumen de veredictos centrales, un análisis detallado, la asignación al núcleo y luego `display_consistency_report()` imprime las tensiones registradas.

## Formato JSON {#json-format}

Un caso completo se ve así:

```json
{
  "action_description": "I promised to cover a friend's library shift. I left to help a classmate study, without arranging cover.",
  "universalized_result": {
    "self_collapse": false,
    "contradiction_in_will": false
  },
  "consequences": {
    "net_flourishing": 0,
    "net_utility": 0,
    "power_expression": 0,
    "individual_impact": {},
    "time_horizon": "MEDIUM"
  },
  "cooperative_outcome": {
    "stable": true,
    "societal_trust_change": 0
  },
  "trust_impact": {
    "breach": false,
    "relationships_affected": [],
    "impact_type": []
  },
  "agent": {
    "agent_type": "FRIEND",
    "virtues": [],
    "vices": []
  },
  "duty_assessment": {
    "duties_upheld": ["BENEFICENCE"],
    "duties_violated": ["FIDELITY"]
  }
}
```

Reglas para JSON:

- Todas las claves de nivel superior y anidadas son obligatorias excepto `Consequences.individual_impact`, que tiene `{}` por defecto.
- Los valores de enumeración son los nombres de los miembros, sensibles a mayúsculas y minúsculas: `"FIDELITY"`, `"FRIEND"`, `"MEDIUM"`.
- `individual_impact` es un objeto cuyas claves son nombres de `ImpactSubject` y cuyos valores son enteros.
- `MoralContext.from_json(path)` carga un archivo; `to_json(path)` escribe uno. `MoralContextManager` agrega un directorio de datos, `save_context`, `load_context`, `list_contexts` y `context_exists`.

La guía [Agregar un caso]({{ '/es/guides/add-a-case/' | relative_url }}) muestra la ruta de Python, la de solo JSON y la completamente especificada. La tabla generada a continuación enumera los casos públicos seleccionados; el caso `suicide` se incluye para pruebas de regresión y para la CLI, pero se excluye deliberadamente de las superficies públicas.

{% include generated/case-inventory.md %}

## CLI {#cli}

El comando `morals` es una interfaz de una sola ejecución para el mismo motor. El script de consola instalado y `python3 -m morals` se comportan igual, y ninguno es interactivo.

```sh
morals --help
morals --version          # 0.7.0
```

Sin argumentos, `morals` imprime su ayuda y sale con 0. No ejecuta la demostración; usa `morals demo` para eso.

| Comando | Qué hace |
| --- | --- |
| `morals demo` | Ejecuta los nueve casos de demostración originales (texto). |
| `morals run INPUT` | Evalúa un caso completo o un documento de evaluación. `INPUT` es un archivo JSON, `-` para la entrada estándar, o `--case NAME`. |
| `morals analyze INPUT` | Informa la determinación finita, la relevancia, las razones, la adquisición, las pruebas simbólicas, la determinación del perfil y el uso del presupuesto. Admite dominios explícitos, preajustes de investigación, modelos explícitos de prior/costos, anulaciones de presupuesto y `--require-determined`. |
| `morals validate INPUT` | Valida un caso completo o una evaluación e informa la preparación. |
| `morals new [--case NAME]` | Escribe una plantilla de caso válida y editable, o exporta un caso público incluido. |
| `morals compare INPUT INPUT` | Compara las premisas y los veredictos seleccionados de dos casos. |
| `morals sweep INPUT` | Varía una premisa escalar en un rango o un conjunto de valores. |
| `morals batch [INPUT ...]` | Evalúa muchos casos e informa agregados descriptivos. |
| `morals schema` | Imprime el JSON Schema para una entrada de caso. |
| `morals replay FILE [--allow-semantic-match]` | Reproduce un registro guardado; estricto por defecto, con opción semántica explícita. |
| `morals engines` | Lista los ocho motores y sus valores de veredicto. |
| `morals cases` | Lista los casos públicos incluidos. |

`run` y `validate` requieren exactamente una fuente de entrada. Una entrada ausente es un error de uso (salida 2), no una espera en la entrada estándar; usa `-` para leer la entrada estándar explícitamente.

`analyze` es el informe de suficiencia, no un noveno veredicto. Acepta un caso completo o una
evaluación; `--reason` calcula las familias de razones, `--foil VERDICT` añade cubos que excluyen el
contraste (un solo motor), `--domain FILE` aporta un dominio finito explícito con versión,
`--preset research` aporta los cortes de investigación etiquetados, y `--prior/--costs` aportan un
modelo explícito de costo esperado (un solo motor). `--budget NAME=VALUE` sobrescribe una reserva de
recursos para esa llamada. Un resultado no admitido, condicional, incompleto, desconocido o de
contraejemplo es válido y sale con 0. Una parada suave del presupuesto escribe un documento parcial
honesto y sale con 0; una parada dura escribe el documento parcial conservado y sale con 1.
`--require-determined` sale con 1 a menos que cada motor seleccionado esté determinado
incondicionalmente, incluida una prueba simbólica completa que califique cuando el análisis finito
está admitido o no se admite solo porque el dominio aplicable es ilimitado. Una evaluación exacta
fuera del dominio finito declarado o una intersección vacía entre evaluación y declaración no
califican. El documento siempre se escribe. Consulta
[Analizar un caso]({{ '/es/guides/analyze/' | relative_url }}).

```sh
morals run --case trolley_switch
morals run case.json --format json
morals run partial.json --engine rawlsian --format json
morals run partial.json --engine rawlsian --require-determined
morals analyze partial.json --engine rawlsian --reason
morals analyze partial.json --engine rawlsian --preset research --reason
morals analyze partial.json --engine rawlsian --domain domain.json --budget completions=500000
morals analyze partial.json --engine rawlsian --prior prior.json --costs costs.json
morals validate --case trolley_switch
morals validate --case trolley_switch --engine rawlsian
cat case.json | morals run -o result.md --format markdown
morals run --case trolley_switch --format json --output result.json
morals new --case trolley_switch -o my_case.json
morals compare --case trolley_switch --case trolley_fat_man --format json
morals sweep --case trolley_switch --premise consequences.net_utility --from -20 --to 20 --step 1
morals batch --bundled --format json
```

Cada comando que produce salida acepta `-o/--output FILE`; por defecto es la salida estándar. `run`, `validate`, `replay`, `engines` y `cases` aceptan `-f/--format`. `run`, `replay`, `engines` y `cases` admiten `text`, `json` y `markdown`; `validate` admite `text` y `json`. El informe Markdown de `run` incluye las premisas efectivas, la versión y la revisión del código fuente del motor, la tabla de veredictos y cualquier nota de consistencia, así que se puede reproducir por sí solo. Se rechaza un archivo de salida que resuelva al mismo archivo de entrada del comando.

### Contrato de resultado (con versión) {#result-contract}

`run --format json` escribe un documento. `schema_version` versiona el contrato de resultado por separado de la versión del paquete.

```json
{
  "schema_version": "1",
  "case": {"name": "trolley_switch", "premises": {"action_description": "..."}},
  "engine": {"version": "0.7.0", "revision": "sha256 of the engine sources"},
  "verdicts": {"Kantian": {"value": "Permissible", "core": "GOOD", "quality": "..."}},
  "consistency": []
}
```

Las premisas se repiten para que el documento sea autocontenido y reproducible. Cualquier consumidor puede construirlo con `build_result_document()` en `morals.adapters.results`, y las claves de veredicto son las mismas `value`/`core`/`quality` que usa el registro de auditoría.

### Contrato de comparación (con versión) {#comparison-contract}

`morals compare --format json` escribe un documento con `schema_version` `"1"`. Cualquier consumidor puede construirlo con `build_comparison_document()` en `morals.adapters.comparison`.

```json
{
  "schema_version": "1",
  "cases": [
    {"name": "original", "premises": {}},
    {"name": "modified", "premises": {}}
  ],
  "premise_diff": [{"path": "consequences.net_utility", "op": "changed", "left": 4, "right": 10}],
  "verdicts": [
    {"engine": "Kantian",
     "left": {"value": "Permissible", "core": "GOOD", "quality": "..."},
     "right": {"value": "Permissible", "core": "GOOD", "quality": "..."},
     "value_changed": false, "core_changed": false}
  ],
  "summary": {"engines": 8, "value_changed": 2, "core_changed": 1,
              "value_changed_only": 1, "unchanged": 6},
  "consistency": {"left": [], "right": []},
  "engine": {"version": "0.7.0", "revision": "sha256 of the engine sources"}
}
```

Las entradas de veredicto siguen el orden del registro del ejecutor, no una lista separada de la CLI. `value_changed` compara las etiquetas propias de cada tradición; `core_changed` compara la asignación GOOD/BAD/NEUTRAL. Son independientes: un veredicto puede cambiar mientras su valor central sigue igual. Una entrada de `premise_diff` tiene `path`, `op` (`changed`, `added` o `removed`) y los valores `left`/`right` que correspondan a esa operación.

Las diferencias de premisas se calculan sobre premisas *efectivas*: ambos casos se analizan como `MoralContext`, así que un campo opcional ausente y un valor predeterminado explícito se comparan como iguales. Los diccionarios se comparan clave por clave y las listas como secuencias ordenadas con multiplicidad. Las reglas rossianas y nietzscheanas cuentan entradas, así que la multiplicidad les importa. El orden también afecta a la implementación actual de Ethics of Care, que suma pesos de relación en punto flotante en el orden de la lista antes de truncar el total. Es una limitación numérica conocida del algoritmo, no una propiedad filosófica intencional: reordenar relaciones idénticas puede cambiar la puntuación truncada y el veredicto. La comparación conserva el orden para informar la diferencia que ve el motor. El algoritmo no cambia en esta versión.

La comparación informa diferencias observadas. Nunca nombra una sola premisa como la causa de un veredicto cambiado, porque una comparación puede cambiar varias premisas a la vez.

### Contrato de barrido (con versión) {#sweep-contract}

`morals sweep --format json` escribe un documento con `schema_version` `"1"`. Cualquier consumidor puede construirlo con `build_sweep_document()` en `morals.adapters.sweep`. Un barrido varía exactamente una premisa escalar; `sweepable_leaf_paths()` enumera las rutas con puntos que se pueden variar, y `sweep_leaf_kind()` devuelve `integer`, `boolean` o `enum` para una ruta. Las premisas de lista y de diccionario se rechazan.

```json
{
  "schema_version": "1",
  "case": {"name": "trolley_switch", "premises": {"action_description": "..."}},
  "swept": {"path": "consequences.net_utility", "kind": "integer", "base_value": 4},
  "points": [
    {"value": -2, "premises": {"consequences": {"net_utility": -2}},
     "verdicts": {"Utilitarian": {"value": "Impermissible", "core": "BAD", "quality": "..."}},
     "consistency": []},
    {"value": -1, "premises": {"consequences": {"net_utility": -1}},
     "verdicts": {"Utilitarian": {"value": "Permissible", "core": "GOOD", "quality": "..."}},
     "consistency": []}
  ],
  "transitions": [
    {"engine": "Utilitarian", "from_index": 0, "to_index": 1,
     "from_value": -2, "to_value": -1,
     "from_verdict": "Impermissible", "to_verdict": "Permissible",
     "from_core": "BAD", "to_core": "GOOD", "core_changed": true}
  ],
  "stable_runs": [
    {"engine": "Kantian", "start_index": 0, "end_index": 1,
     "start_value": -2, "end_value": -1, "count": 2,
     "verdict": "Permissible", "core": "GOOD"}
  ],
  "summary": {"evaluations": 2, "engines": 8, "value_transitions": 1,
              "core_transitions": 1, "value_only_transitions": 0,
              "stable_engines": 7, "stability_scope": "tested_values_only"},
  "consistency": [],
  "engine": {"version": "0.7.0", "revision": "sha256 of the engine sources"}
}
```

Los ejemplos abrevian los arreglos largos con `...`; un documento real enumera cada punto, cada motor y las premisas efectivas completas. `points` están en orden de prueba y cada uno registra las premisas efectivas exactas evaluadas. Una **transición** es un cambio en el veredicto de un motor entre dos puntos consecutivos; lleva ambos índices y ambos valores, así que los valores repetidos siguen siendo distinguibles. Una **racha estable** es una racha máxima de puntos consecutivos con un veredicto sin cambios. `stability_scope` siempre es `"tested_values_only"`: la estabilidad se observa solo en los valores probados, y un valor no probado puede diferir. Una transición con `core_changed` falso es un cambio de veredicto que deja intacta la clasificación GOOD/BAD/NEUTRAL. El documento no hace ninguna afirmación de probabilidad ni de confianza.

### Contrato de lote (con versión) {#batch-contract}

`morals batch --format json` escribe un documento con `schema_version` `"1"`. Cualquier consumidor puede construirlo con `build_batch_document()` en `morals.adapters.batch`.

```json
{
  "schema_version": "1",
  "cases": [
    {"index": 0, "name": "trolley_switch", "source": "trolley_switch", "status": "ok",
     "errors": [], "result": {"schema_version": "1", "verdicts": {"...": {}}}},
    {"index": 1, "name": "broken", "source": "broken.json", "status": "error",
     "errors": ["$.consequences: required field is missing"]}
  ],
  "summary": {
    "total_cases": 2, "evaluated": 1, "errors": 1,
    "verdict_distributions": {"Kantian": {"Permissible": 1}},
    "core_distributions": {"Kantian": {"GOOD": 1, "BAD": 0, "NEUTRAL": 0}},
    "core_totals": {"GOOD": 7, "BAD": 0, "NEUTRAL": 1},
    "unanimous_cases": [],
    "non_unanimous_cases": [{"index": 0, "name": "trolley_switch", "source": "trolley_switch"}],
    "unanimous_count": 0, "non_unanimous_count": 1
  },
  "core_agreement": [
    {"index": 0, "name": "trolley_switch", "source": "trolley_switch", "unanimous": false,
     "groups": {"GOOD": ["Kantian", "...", "Rawlsian"], "NEUTRAL": ["Ethics of Care"]},
     "plurality_cores": ["GOOD"], "plurality_tied": false}
  ],
  "consistency": [],
  "engine": {"version": "0.7.0", "revision": "sha256 of the engine sources"}
}
```

Este ejemplo abrevia los arreglos largos con `...`; un documento real enumera los ocho motores y todos los casos. `cases` conserva el orden de entrada, y cada caso lleva un `index` y su `source`, así que las etiquetas duplicadas siguen siendo distintas. Un caso válido incrusta el documento de resultado completo en `result`. Un fallo de entrada (ilegible o inválido) conserva sus `errors` y no tiene `result` ni `premises`, porque no se construyó ningún contexto. Un caso que valida pero falla durante la evaluación también tiene `status` `"error"` y `errors`, pero conserva las `premises` efectivas que estaba evaluando, así que el fallo numérico se puede investigar de forma independiente. Los agregados cubren solo los casos evaluados. `verdict_distributions` cuenta las etiquetas propias de cada tradición; `core_distributions` siempre lista `GOOD`, `BAD` y `NEUTRAL`; `core_totals` agrega los ocho motores. Un caso **unánime** tiene el mismo valor central para los ocho motores. `core_agreement` enumera los grupos de cada caso por valor central y todas las `plurality_cores` empatadas en el máximo, sin elegir un ganador arbitrario. El acuerdo es un recuento descriptivo, no corrección ni una frecuencia estadística.

### Esquema de entrada (con versión) {#input-schema}

`morals schema` imprime JSON Schema draft-07 para una entrada de caso, generado a partir de las enumeraciones y dataclasses del motor. `INPUT_SCHEMA_VERSION` versiona el contrato, y `$id` apunta a `.../schemas/case-input-v1.json`. Un agente de IA puede leer el esquema, construir un caso y llamar a `run`. `build_case_template()` en `morals.adapters.schema` devuelve un documento de partida completo y válido construido con los valores predeterminados del modelo; `morals new` lo escribe como JSON.

El validador de la CLI (`validate_case`) es deliberadamente más estricto que la API de Python: rechaza claves de objeto desconocidas e informa todos los errores a la vez, mientras que `MoralContext.from_dict` ignora las claves desconocidas y lanza en el primer error. Una diferencia es inevitable: JSON Schema draft-07 considera entero a un flotante integral como `4.0`, pero las dataclasses requieren un `int` verdadero, así que `validate_case` rechaza `4.0` mediante su comprobación final de ida y vuelta por la dataclass.

### Códigos de salida {#exit-codes}

| Código | Significado |
| --- | --- |
| 0 | Éxito: ayuda, versión, demostración, una ejecución, comparación o barrido completado (cualquier veredicto), un lote evaluado por completo, un caso válido, un archivo de caso escrito, esquema, una reproducción coincidente, motores, requisitos, casos, un análisis válido (incluidos resultados no admitidos, condicionales, incompletos, desconocidos o de contraejemplo), o una parada suave del presupuesto |
| 1 | Error de ejecución: archivo ausente o ilegible, UTF-8 inválido, JSON inválido o demasiado anidado, un número demasiado grande para analizar o evaluar, caso o documento de entrada de análisis inválido, familia o versión de documento no admitida, selección de motor desconocida, discrepancia en la reproducción, fallo al escribir la salida, negativa a reemplazar un archivo sin `--force`, negativa a sobrescribir un caso incluido, colisión entrada/salida, un barrido que no se puede construir, un lote con al menos un caso fallido o indeterminado, una parada dura del presupuesto de análisis, o un `analyze --require-determined` incumplido |
| 2 | Error de uso: entrada ausente o en conflicto, entradas de comparación mezcladas, un token de `--engine` vacío, un dominio de barrido inválido, límite de evaluaciones superado, opción desconocida, entradas de análisis en conflicto, `--domain` con `--preset`, desajuste de prior/costo o uso con varios motores, contraste con varios motores, o una anulación de `--budget` inválida |

Un veredicto moral desfavorable no es un fallo. `run --case mass_surveillance` sale con 0 aunque los motores devuelvan veredictos desfavorables. Con `--format json`, un error de ejecución se escribe en la salida estándar de error como `{"error": "..."}`, con una lista `"errors"` añadida cuando el caso no superó la validación.

`morals cases` lista los casos públicos curados. El caso `suicide` sigue incluido para la regresión y la demostración, pero nunca se lista y no se puede cargar con `--case`; aún puede ejecutarse desde su archivo o mediante `morals demo`.

Para agregar un caso a la demostración, sigue el patrón de `morals/cli/demo.py`: construye el contexto, llama a `run_engines` con un nombre único y agrega una llamada `display_results` de `morals.cli.render`. Agrega casos reutilizables a `morals/data/cases/` y a `morals/data/catalog.py`.

## Scripts y documentos generados {#scripts-and-generated-docs}

| Script | Qué hace |
| --- | --- |
| `python3 -m scripts.generate_docs` | Regenera los datos, los bloques del README, la salida de ejemplo, los inventarios de enumeraciones, valores y casos, y el registro de auditoría guardado. `--check` no escribe nada y falla si algo está desactualizado. |
| `python3 -m scripts.generate_comparison` | Actualiza `docs/_data/trolley.json` para la página de inicio. |
| `python3 -m scripts.generate_gallery` | Actualiza `docs/_data/gallery.json` para la galería seleccionada. |
| `python3 -m scripts.check` | Ejecuta ruff, la verificación de formato de ruff, mypy, pytest y `generate_docs --check`. |
| `python3 -m scripts.replay_audit <file>` | Reproduce un registro de auditoría guardado y compara veredictos, decisión, versión del paquete, revisión del código fuente del motor y versión de la política. Sale con código 0 solo cuando los cinco coinciden. |
| `morals/data/catalog.py` | No es un comando; el módulo contiene las tuplas explícitas `BUNDLED_CASES`, `PUBLIC_GALLERY_CASES` y `PUBLIC_HOMEPAGE_CASES`. `scripts/case_catalog.py` las reexporta para importaciones antiguas. |

CI ejecuta pytest y `generate_docs --check` en Python 3.11, 3.12, 3.13, 3.14 y 3.15, con una verificación experimental no bloqueante en Python 3.16. El lint es solo local; `scripts.check` es la puerta local.

## Empaquetado y API de Python {#packaging-and-python-api}

Objective Morality 0.7.0 es la versión publicada actual (2026-12-09). La versión 0.6.0 es la anterior versión publicada. Ambas requieren Python 3.11 o posterior y no tienen dependencias en tiempo de ejecución. Los artefactos 0.5.0 siguen disponibles en [PyPI](https://pypi.org/project/objective-morality/) con su compatibilidad histórica con Python 3.9 y son anteriores a las superficies de evaluación, selección y adaptadores.

```sh
python3 -m pip install objective-morality
python3 -m pip install -e ".[dev]"   # contribuyentes, desde un clon
morals --help     # console script, same as python3 -m morals
```

La API pública es la raíz del paquete `morals`: `from morals import ...`. Exporta `MoralContext` y sus tipos anidados, los motores y `MoralEngineRunner`, los tipos de veredicto, `MoralContextManager`, las funciones de política y reproducción del guardrail, `context_from_json` / `context_to_json`, `load_bundled_case` / `bundled_case_names`, `build_case_schema` / `build_case_template` / `validate_case`, `build_result_document` / `verdict_summary`, `build_comparison_document` / `compare_premises` / `PremiseDiff`, `build_sweep_document` / `sweepable_leaf_paths` / `sweep_leaf_kind`, `build_batch_document`, y las constantes `INPUT_SCHEMA_VERSION` / `RESULT_SCHEMA_VERSION` / `COMPARISON_SCHEMA_VERSION` / `SWEEP_SCHEMA_VERSION` / `BATCH_SCHEMA_VERSION`.

La versión 0.7.0 añade `analyze_sufficiency`, `build_sufficiency_document`,
`SufficiencyAnalysis`, `EngineSufficiency`, `EngineFiniteAnalysis`, `EngineSelection`,
`analysis_revision`, `SUFFICIENCY_DOCUMENT_KIND`, `SUFFICIENCY_SCHEMA_VERSION`, los tipos de registro
y estado del análisis (`Scan`, `Relevance`, `Reason`, `ReasonSet`, `FoilReport`, `PermissiveResult`,
`AcquisitionResult`, `ExpectedCostResult`, `ThresholdProof`, `ProfileReport` y sus registros de
apoyo), los tipos de presupuesto (`BudgetLedger`, `BudgetUsage`, `BudgetPool`, `ResourceBudget`,
`BudgetExhausted`) y los modelos explícitos de prior/costos. Estos nombres se resuelven de forma
perezosa en el primer acceso, así que `import morals` no carga los adaptadores de computación ni de
análisis. La superficie curada excluye mecanismos internos como `prove_threshold`, `SymInt`,
`Classifier`, `Verdict`, `build_engine_analysis` y `profile_determination`. `CorrelatedPrior` es
código de implementación interno y se aplaza a 0.8.

Las carpetas bajo `morals/` son internas y pueden reorganizarse entre versiones.

`morals.__version__` es la versión del paquete. Se declara en `morals/_version.py` y `pyproject.toml`; actualiza ambos juntos al publicar. `morals/py.typed` marca el paquete como tipado. `CHANGELOG.md` registra los hitos de desarrollo, y `RELEASING.md` documenta la política de versiones y el procedimiento de publicación del mantenedor. El flujo de publicación (`.github/workflows/release.yml`) compila y verifica los artefactos y crea la GitHub Release; la publicación en un índice es el flujo `.github/workflows/publish.yml`, que se ejecuta manualmente por separado y publica una Release existente sin recompilarla.

En 0.2.0 se eliminaron los métodos de conveniencia `MoralContext.to_json` y `MoralContext.from_json`. Usa `context_to_json` / `context_from_json` para un archivo, o `MoralContextManager` para un directorio de datos. Los nombres de campo JSON y el formato de archivo no cambian.

En 0.3.0 el script de consola se convirtió en una CLI de una sola ejecución. `morals` sin argumentos ahora imprime la ayuda en lugar de ejecutar la demostración; usa `morals demo` para los nueve casos. Los casos incluidos se movieron de `moral_data/` al paquete en `morals/data/cases/`, así que se distribuyen con la wheel; `moral_data/` es ahora un directorio escribible que la demostración y los ejemplos crean en tiempo de ejecución. Los veredictos, el formato JSON de los casos y el formato del registro de auditoría no cambian.

En 0.4.0 la CLI incorporó `morals new` y `morals compare`. `new` escribe una plantilla válida y editable o exporta un caso incluido; `compare` evalúa dos casos e informa diferencias de premisas y cambios de veredicto. La comparación añade un contrato de documento con versión; las reglas del motor, los veredictos, el contenido de los casos incluidos, el formato de entrada, el formato de resultado y los registros de auditoría no cambian. El análisis de JSON ahora informa un literal entero demasiado grande como un error limpio en lugar de una traza.

En 0.5.0 la CLI incorporó `morals sweep` y `morals batch`. `sweep` mantiene constantes todas las premisas salvo una premisa escalar e informa cada veredicto, las transiciones observadas y las rachas estables dentro de los valores probados; declara que la estabilidad se observa solo en el dominio probado. `batch` evalúa una colección de casos e informa distribuciones descriptivas de veredictos y valores centrales, recuentos de unanimidad y agrupaciones por valor central, incluidas las pluralidades empatadas sin elegir un ganador. Ambos añaden contratos de documento con versión y están disponibles desde la API de Python. Las reglas del motor, los veredictos, el contenido de los casos incluidos, el formato de entrada, el formato de resultado y los registros de auditoría no cambian. El modelado de incertidumbre estadística y probabilística sigue siendo trabajo futuro; estos informes son descripciones deterministas de los modelos implementados.

## Puntos de extensión {#extension-points}

- **Agregar un caso:** [Agregar un caso]({{ '/es/guides/add-a-case/' | relative_url }}). Un caso es un `MoralContext` más, si lo quieres en la CLI o en la galería, un archivo JSON y una entrada en el catálogo.
- **Agregar un motor:** [Agregar un framework]({{ '/es/guides/add-a-framework/' | relative_url }}). Hereda de `MoralEngine`, devuelve un `PhilosophicalMoralValue`, regístralo en un ejecutor y agrega pruebas y documentación.
- **Agregar un tipo de veredicto:** hereda de `PhilosophicalMoralValue`, implementa `to_core()` y `moral_quality()`, y decide si el nuevo tipo necesita una nueva verificación de consistencia.
- **Agregar un miembro de enumeración:** hazlo deliberadamente. `DutyType` está cerrado porque los pesos rossianos lo suponen. `RelationshipType` e `ImpactSubject` alimentan la regla de Ethics of Care; agregar una relación sin un peso recurre a 0.5. Actualiza la referencia, el inventario generado y las pruebas.
- **Agregar una página de documentación:** agrega el front matter con un `permalink`, usa `layout: landing`, agrégala al encabezado o al pie y agrega una prueba de que la página y sus enlaces existen.

## Limitaciones y no objetivos {#limitations-and-non-goals}

- **No es un oráculo moral.** El motor compara modelos explícitos; no descubre una única respuesta correcta.
- **No hay un motor de resolución.** Cuando los modelos discrepan, el ejecutor informa la discrepancia. No decide qué modelo gana.
- **Análisis de texto limitado.** La mayoría de los modelos lee solo campos estructurados. Ethics of Care también lee palabras relacionadas con el cuidado en `action_description`, así que poner un hecho solo en la descripción puede cambiar el veredicto de ese modelo, pero no el de los demás.
- **Indicadores indirectos.** La regla Rawlsian usa el cambio de confianza como indicador indirecto de justicia. La regla Aristotelian usa el florecimiento y la estabilidad como indicadores indirectos de carácter. La regla Nietzschean usa la expresión de poder y el florecimiento como indicadores indirectos de afirmación de la vida. Nombra el indicador indirecto cuando te apoyes en él.
- **Un artefacto numérico en Ethics of Care.** `_evaluate_relationship_impact()` suma pesos en punto flotante en el orden en que se enumeran las relaciones y luego trunca el total. Reordenar relaciones idénticas puede cambiar la puntuación en un límite y, por tanto, el veredicto. Es una limitación de la implementación, no una afirmación de que el orden tenga peso moral. La comparación conserva el orden de la lista para informar la diferencia con fidelidad; el algoritmo no cambia en esta versión.
- **Sin calibración empírica.** Los pesos son elecciones del autor, no estimaciones de un estudio.
- **Sin LLM en el circuito.** El motor no llama a un modelo y no conoce hechos fuera del contexto. La aplicación aporta esos hechos.
- **Sin persistencia más allá de JSON.** El motor no mantiene una base de datos. El módulo de guardrail escribe un registro de auditoría JSON; quien llama decide dónde guardarlo.
- **No es asesoramiento legal, médico ni de seguridad.** La política de liberación de un proveedor sigue siendo responsabilidad del proveedor.

## Receta del rastro de auditoría {#audit-trail-recipe}

Usa las funciones de guardrail exportadas por `morals` cuando necesites un registro que otra persona pueda reproducir.

1. **Construye el contexto** a partir de los hechos que la aplicación conoce. Mantén las premisas estructuradas en el registro.
2. **Ejecuta el motor** con `MoralEngineRunner().run_engines(...)`.
3. **Registra la evidencia de autorización** que usó la aplicación, como el estado de la lista de acceso, la fuente y la referencia.
4. **Aplica la política del proveedor** con `decide_release()` o tu propia política. Mantén la versión de la política.
5. **Construye el registro** con `build_audit_record()`. Incluye el ID de la solicitud, la marca de tiempo de quien llama, la versión del motor, la revisión del motor, la versión de la política, las premisas, los veredictos, la evidencia y la decisión.
6. **Guárdalo** con `AuditRecord.to_json(path)`.
7. **Reprodúcelo** con `replay_audit_file(path)` o `python3 -m scripts.replay_audit path`. Una reproducción exitosa establece que las premisas registradas, con la versión actual del paquete, la revisión del código fuente del motor y la versión de la política, reproducen los veredictos y la decisión registrados. No prueba que el registro nunca se editó: una premisa modificada puede producir el mismo veredicto, y una edición que preserve todas las salidas pasaría. Guarda el registro en un almacén de solo anexión o firmado si la procedencia importa.

```python
from morals import (
	AuthorizationEvidence,
	AuthorizationStatus,
	MoralEngineRunner,
	build_audit_record,
	decide_release,
)

context = ...
results = MoralEngineRunner().run_engines("report_misaddressed", context)
evidence = AuthorizationEvidence(AuthorizationStatus.KNOWN_UNAUTHORIZED, "access-list", "ext-9931")
decision = decide_release(evidence)
record = build_audit_record("REQ-001", "2026-12-06T00:00:00Z", context, results, evidence, decision)
record.to_json("report_audit.json")
```

La revisión del motor es un resumen SHA-256 sobre cada módulo que puede cambiar un veredicto: todo `morals/philosophy/` más `morals/adapters/serialization.py`. La política del proveedor, el seguimiento de revisión y la CLI quedan excluidos. La versión del paquete cambia con las publicaciones; la revisión cambia cuando cambia ese código fuente o sus rutas de archivo. Los registros de auditoría históricos conservan la revisión que registraron; la reproducción informa una discrepancia en lugar de reescribirlos. Aumenta `POLICY_VERSION` cuando cambie la política de liberación del proveedor. No pongas la hora del reloj dentro del motor; quien llama proporciona la marca de tiempo.

## Glosario {#glossary}

- **Deber prima facie:** un deber que obliga a menos que entre en conflicto con un deber más fuerte. Los siete deberes de Ross son fidelidad, reparación, gratitud, justicia, beneficencia, superación personal y no maleficencia.
- **Universalizabilidad:** la prueba kantiana de si un principio podría ser adoptado por todos sin contradicción.
- **Imperativo categórico:** la prueba de Kant de una máxima que obliga independientemente del deseo.
- **Velo de la ignorancia:** el dispositivo de Rawls para elegir principios sin conocer el propio lugar en la sociedad.
- **Eudaimonia:** el florecimiento de Aristóteles, el fin de la actividad virtuosa.
- **Voluntad de poder (will to power):** el nombre de Nietzsche para el impulso de expresar fuerza y crear valor.
- **Ética del cuidado (ethics of care):** un enfoque que parte de las relaciones, la dependencia y las necesidades concretas en lugar de reglas abstractas.
- **Convergencia:** tradiciones distintas que llegan al mismo veredicto por razones distintas.
- **Rastro de auditoría:** el registro de entradas, evidencia, veredictos, versiones y decisiones que permite a un revisor reproducir un juicio.
