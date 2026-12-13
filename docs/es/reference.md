---
layout: landing
lang: es-419
locale: es_419
title: "Referencia del proyecto"
description: "Cada parte de Objective Morality: arquitectura, perfil canónico de motores, documento de caso con claves, estados, informes, JSON, CLI, puntos de extensión, limitaciones y reproducción de auditoría."
permalink: /es/reference/
---

# Referencia del proyecto {#project-reference}

Esta página explica todo el proyecto. Es la página que debes leer cuando necesitas saber qué significa un campo, qué modelo lo lee, cómo se produce un veredicto o dónde cambiar algo. Supone que puedes leer Python, pero no que hayas visto antes este repositorio.

## Contenido {#contents}

- [Qué es este proyecto](#what-this-project-is)
- [Principios de diseño](#design-principles)
- [Mapa del repositorio](#repository-map)
- [Flujo de ejecución](#execution-flow)
- [El perfil canónico de motores](#the-canonical-engine-profile)
- [El documento de caso](#the-case-document)
- [El ejecutor y los estados de decisión](#the-runner-and-decision-statuses)
- [Informes](#reports)
- [Formato JSON y familias de documentos](#json-format-and-document-families)
- [CLI](#cli)
- [Scripts y documentos generados](#scripts-and-generated-docs)
- [Empaquetado y API de Python](#packaging-and-python-api)
- [Puntos de extensión](#extension-points)
- [Limitaciones y no objetivos](#limitations-and-non-goals)
- [Receta del rastro de auditoría: registros históricos y reevaluación](#audit-trail-recipe-historical-records-and-re-evaluation)
- [Glosario](#glossary)

## Qué es este proyecto {#what-this-project-is}

Objective Morality tiene dos objetivos.

1. **Hacer comprobable el desacuerdo moral.** Distintas tradiciones suelen converger en un caso concreto por razones diferentes. Este proyecto hace que veintiocho tradiciones evalúen las mismas premisas explícitas, para que un estudiante pueda preguntar dónde convergen y qué supuesto explica un desacuerdo. El registro canónico mantiene una implementación por tradición.
2. **Dar al proveedor de IA algo a lo que apuntar.** Una aplicación puede llamar al motor antes de que un asistente responda o actúe, aplicar su propia política a los veredictos y conservar un registro de auditoría de las premisas, los juicios, la versión del motor, la revisión del motor, la versión de la política y la decisión. Un revisor puede entonces reproducir el registro y separar "el motor juzgó esto" de "el proveedor eligió esto".

El motor devuelve el veredicto propio de cada motor seleccionado. No promedia los veredictos en una sola respuesta ni elige un ganador. El valor `GOOD`/`BAD`/`NEUTRAL` es una proyección de comparación con pérdida, nunca un consenso.

"Objetivo" aquí no significa que el motor descubra una única verdad moral. Significa que las entradas son explícitas, las reglas son deterministas e inspeccionables, y dos personas pueden reproducir la misma comparación.

## Principios de diseño {#design-principles}

- **Premisas explícitas.** Cada motor lee solo las claves de premisa que declara su contrato. Los autores del caso aportan los hechos, predicciones, intenciones y juicios institucionales; el motor no los infiere de la prosa. El motor corregido de ética del cuidado tampoco analiza la descripción de la acción.
- **La ausencia es desconocida.** Un caso con claves solo lleva lo que el llamador evaluó. Una clave ausente es desconocida, no cero, falsa ni neutral. El cargador nunca sustituye un valor predeterminado.
- **Determinista y sin conexión.** Dado el mismo documento de caso, perfil seleccionado y revisión del motor, los veredictos son los mismos. No hay llamada de red, llamada oculta a un modelo ni aleatoriedad.
- **Tradiciones independientes.** Cada motor tiene su propia pregunta, vocabulario de veredicto y regla. El ejecutor los compara en lugar de fusionarlos.
- **Comparación por encima del consenso.** La coincidencia es información; el desacuerdo también. El informe expone la proyección de comparación y su pérdida en lugar de tratar la coincidencia como corrección.
- **Registros auditables.** Un registro de auditoría conserva las premisas, el perfil seleccionado, los estados, los veredictos, las versiones y la decisión para que un tercero pueda reevaluarlos o reproducirlos.
- **El juicio humano permanece visible.** Las interpretaciones, los grados ordinales, las elecciones de proxy, la selección de casos y la política de publicación son elecciones. La documentación lo dice.

## Mapa del repositorio {#repository-map}

```text
ObjectiveMorality/
├── morals/                        El paquete del motor
│   ├── README.md                  Navegación del paquete y orden de lectura
│   ├── __init__.py                Reexportaciones de la API pública
│   ├── _version.py                Versión en tiempo de ejecución (sincronizar con pyproject.toml)
│   ├── philosophy/                La filosofía codificada: sin E/S, sin política del proveedor
│   │   ├── premises.py            Dataclasses heredadas del caso completo y enums compartidos
│   │   ├── values.py              Tipos de veredicto heredados y la proyección central
│   │   ├── engine.py              EngineDecision, DecisionStatus, MoralEngine
│   │   ├── contracts.py           Definiciones de premisa, contratos de motor, composición de perfil
│   │   ├── canonical.py           El registro canónico de 28 motores
│   │   ├── expanded_registry.py   Alias 0.8 del registro canónico
│   │   ├── assessment.py          AssessedCase y las entradas exactas/restringidas/inaplicables
│   │   ├── consistency.py         Comprobaciones entre motores con alcance y registros de omisión
│   │   ├── runner.py              Selección y el núcleo único de evaluación run_case
│   │   └── traditions/            Un archivo por tradición ética
│   ├── application/
│   │   ├── evaluation_report.py   Un informe autoritativo y sus formas texto/Markdown/JSON
│   │   ├── agent_authoring.py     Protocolo de creación guiada compatible con JSON para clientes sin terminal
│   │   ├── authoring.py           La sesión interactiva, la planificación de preguntas y el ensamblaje del caso
│   │   ├── guidance.py            Etiquetas y descripciones en lenguaje sencillo para premisas y enums
│   │   └── guardrail.py           Política de autorización, registros de auditoría, reproducción
│   ├── adapters/
│   │   ├── case_document.py       Analizador y esquema del documento de caso con claves
│   │   ├── case_conversion.py     Ayudante de migración de caso completo a documento con claves
│   │   ├── keyed.py               Ayudantes compartidos de comparación/barrido/lote con claves
│   │   ├── comparison.py          Documentos de comparación versionados (completo, seleccionado, con claves)
│   │   ├── sweep.py               Documentos de barrido versionados (completo, seleccionado, con claves)
│   │   ├── batch.py               Documentos de lote versionados (completo, seleccionado, con claves)
│   │   ├── results.py             Documentos de resultado completo y de perfil
│   │   ├── sufficiency*.py        El análisis de suficiencia 0.7 y su documento
│   │   ├── serialization.py       Gestor heredado de guardado/carga de casos completos
│   │   ├── schema.py              JSON Schema y validador heredados del caso completo
│   │   └── revision.py            Revisión determinista del código fuente del motor
│   ├── data/                      Casos completos incluidos y el catálogo público
│   ├── cli/                       CLI de una sola ejecución, presentación y demostración
│   ├── __main__.py                `python3 -m morals`
│   └── py.typed                   Marcador de paquete tipado
├── integrations/                  Especificación de lanzamiento, habilidades compartidas y el servidor MCP
│   ├── mcp/                       La distribución independiente objective-morality-mcp
│   ├── mcp_launcher/              Lanzador de entorno privado y bloqueo con hashes
│   └── workflows/skills/          Habilidades compartidas demo, interview y what-if
├── plugins/                       Directorios de plugins nativos generados
│   └── objective-morality/mcp/    Paquete MCP generado para el plugin de Claude Code
├── .claude-plugin/                Índice del mercado de plugins de Claude Code
├── .vscode/mcp.json               Alternativa MCP independiente para VS Code
├── server.json                    Metadatos publicados del registro MCP
├── scripts/                       Generadores, comprobaciones y CLI de reproducción
├── docs/                          Sitio Jekyll
├── tests/                         Suite pytest y fixtures de regresión
├── AGENTS.md                      Estándares de ingeniería para personas y agentes
├── CLAUDE.md                      Importa AGENTS.md
├── pyproject.toml                 Configuración de empaquetado, ruff, mypy, pytest
├── LICENSE                        MIT
├── CHANGELOG.md                   Hitos de desarrollo y notas de versión
└── RELEASING.md                   Procedimiento de publicación y política de versiones
```

Las dependencias apuntan hacia dentro: `cli/` y `application/` dependen de `philosophy/`; `adapters/` depende de `philosophy/`; `philosophy/` no importa nada fuera de su carpeta. Los consumidores importan desde la raíz del paquete, `from morals import ...`.

## Flujo de ejecución {#execution-flow}

```text
documento de caso con claves, caso completo o documento de evaluación
  → parse_case_document / load_assessment_document / AssessedCase.from_context
  → AssessedCase (entradas exactas, restringidas, inaplicables o ausentes)
  → MoralEngineRunner.run_case(action, assessed_case)
  → un EngineDecision por motor seleccionado (determinado o indeterminado)
  → ProfileResult
  → build_evaluation_report → EvaluationReport
  → texto (summary/standard/verbose), Markdown (mismos niveles) o JSON versionado
  → comparación, barrido, lote o registro de auditoría con claves opcional → reproducción
```

`run_engines(action, context)` es el adaptador heredado del caso completo. Llama al mismo núcleo `run_case` mediante una conversión totalmente exacta y devuelve el diccionario de versión 1 indexado por nombre de visualización.

## El perfil canónico de motores {#the-canonical-engine-profile}

El registro canónico en `morals/philosophy/canonical.py` es el registro predeterminado. Contiene veintiocho motores en un orden público estable. Cada motor aparece una vez. Ocho fueron corregidos en la pasada de investigación 0.8; veinte son implementaciones de primera pasada con sus propias lecturas declaradas y declaraciones públicas de limitaciones. "Primera pasada" es una declaración de madurez, no una afirmación de que la tradición quede agotada por la regla.

`morals engines` imprime las identidades vivas, versiones de contrato, recuentos de premisas, ID de implementación y valores de veredicto. El inventario generado siguiente proviene del mismo registro:

{% include generated/engine-inventory.md %}

### Orden del perfil e identidades {#profile-order-and-identities}

| # | ID del motor | Nombre visible | Vocabulario de veredicto | Premisas |
| --- | --- | --- | --- | --- |
| 1 | `kantian` | Kantian | Impermissible perfect duty, Impermissible imperfect duty, Obligatory from duty, Obligatory without moral worth, Permissible from duty, Permissible from inclination | 6 |
| 2 | `utilitarian` | Utilitarian | Optimal, Tied optimal, Trivially optimal, Suboptimal, Undetermined | 5 |
| 3 | `aristotelian` | Aristotelian | Virtuous, Continent, Incontinent, Vicious, Not assessed | 6 |
| 4 | `contractualist` | Contractualist | Justifiable, Unjustifiable, Undetermined, Not applicable | 9 |
| 5 | `rossian` | Rossian | Not overridden, Prima facie overridden, Judgment required, Insufficient information | 4 |
| 6 | `nietzschean` | Nietzschean | Noble valuation, Slave valuation, Mixed valuation, Undiagnosed | 7 |
| 7 | `ethics_of_care` | Ethics of Care | Caring, Uncaring, Neutral, Insufficient information | 3 |
| 8 | `rawlsian` | Rawlsian | Just basic structure, Violates equal basic liberties, Violates fair value of political liberties, Violates fair equality of opportunity, Violates difference principle | 5 |
| 9 | `buddhist` | Buddhist | Skillful, Mixed, Unskillful, Undetermined | 5 |
| 10 | `confucian` | Confucian | Exemplary, Ritualistic, Unrefined, Petty, Unfilial, Public duty violated, Ungraded care, Unformed | 6 |
| 11 | `mohist` | Mohist | Right, Partial care, Unestablished, No benefit, Harmful, Group harm, Exclusionary, Aggressive war | 6 |
| 12 | `natural_law` | Natural Law | Ordinate, Indifferent, Licit side effect, Disordered object, Disordered intention, Disordered means, Disordered circumstances | 6 |
| 13 | `stoic` | Stoic | Right action, Appropriate action, Wrong action, Outside control | 6 |
| 14 | `ubuntu` | Ubuntu | Harmonious, Goodwill without identity, Identity without goodwill, Costly harmony, Harms flourishing, Discordant, Violates recognition, Relationally idle | 4 |
| 15 | `divine_command` | Divine Command (Adams) | Obligatory, Wrong, Permitted, Supererogatory, Not binding, Conflict, Undetermined | 7 |
| 16 | `existentialist` | Existentialist (Beauvoir/Sartre) | Freedom affirmed, Freedom denied, Ambiguous, Undetermined | 6 |
| 17 | `islamic_ethics` | Islamic (Ashʿarī) | Obligatory, Recommended, Permitted, Disapproved, Forbidden, Interpretive conflict, Undetermined | 3 |
| 18 | `jewish_ethics` | Jewish (Maimonidean) | Body and soul, Body only, Soul only, Body against soul, Soul against body, Neither, Harmful, Conventional detail, Violates prohibition, Conflict, Undetermined | 4 |
| 19 | `bhagavad_gita` | Bhagavad Gītā (Nishkama Karma) | Dharma fulfilled, Dharma fulfilled for world, Dharma neglected, Attached action, Dharma conflict, Undetermined | 6 |
| 20 | `jain` | Jain (Ahimsa) | Careful nonharm, Careless action, Graded harm, Careless harm, Violent intention, Vow violation, Perspective undetermined | 9 |
| 21 | `daoist` | Daoist (Wuwei/Ziran) | Effortless responsiveness, Contrived action, Coercive action, Perspective undetermined | 7 |
| 22 | `pragmatist` | Pragmatist (Dewey) | Warranted experiment, Unreflective habit, Dogmatic fixation, Inquiry foreclosed, Plural demands unresolved, Inquiry incomplete, No problem | 8 |
| 23 | `capabilities` | Capabilities (Nussbaum) | Meets threshold, Falls short, Partially meets, Incomparable, Not applicable, Undetermined | 5 |
| 24 | `rights_based` | Rights (Hohfeldian) | Rights respected, Rights infringed justified, Rights violated, Rights conflict, Rights prioritized, Not applicable, Undetermined | 13 |
| 25 | `discourse_ethics` | Discourse Ethics (Habermas) | Discursively justified, Discursively unjustified, Discourse conditions unmet, Justification underdetermined, Application uncertain, No normative claim | 10 |
| 26 | `moral_sentimentalism` | Sentimentalism (Humean) | Approved, Approved as artificial, Disapproved, Mixed, Undetermined | 6 |
| 27 | `environmental_ethics` | Environmental (Leopold) | Preserves integrity, Partially preserves, Harms integrity, Mixed, Not applicable, Undetermined | 6 |
| 28 | `epicurean` | Epicurean | Choiceworthy, Unchoiceworthy, Unjust but secure, Neutral, Undetermined | 8 |

El perfil actual compone 175 definiciones de premisa distintas en estos 28 contratos. El número se calcula a partir de los motores vivos; no es una promesa congelada. Un veredicto específico de la tradición siempre es autoritativo. Su mapeo `to_core()` es una proyección de comparación, y un motor determinado puede proyectarse a `NEUTRAL` aunque su propio veredicto sea sustantivo (por ejemplo, una acción kantiana permitida pero hecha por inclinación). `UNDETERMINED` y los hallazgos de alcance tampoco son afirmaciones de neutralidad.

Las secciones de motores siguientes exponen la interpretación implementada, las premisas que un caso debe evaluar, la regla, los veredictos, los límites conocidos y las fuentes principales. Las páginas de investigación bajo `docs/research/traditions/` registran exactamente qué se inspeccionó, qué se leyó mediante una fuente secundaria y qué sigue siendo una laguna de adquisición. Una fuente nombrada aquí no implica que el motor reproduzca toda la tradición.

### Kantian (kantiano) {#kantian}

**Pregunta:** ¿Podría todo el mundo actuar según esta máxima sin contradicción, y la acción trata a la humanidad como fin?

**Lectura implementada:** las dos formulaciones del imperativo categórico se mantienen distintas. La Fórmula de la Ley Universal prueba una contradicción en la concepción (deber perfecto) y una contradicción en la voluntad (deber imperfecto). La Fórmula de la Humanidad prueba usar a la humanidad meramente como medio (deber perfecto) y adoptar los fines obligatorios de la humanidad (deber imperfecto). Una máxima que falla cualquiera de las formulaciones falla el deber; el primer fallo encontrado decide si el deber es perfecto o imperfecto. Las dos formulaciones se tratan como convergentes en la práctica, no como analíticamente idénticas. El caso aporta hechos sobre la máxima y sus pruebas, no el veredicto.

**Premisas:** `kantian.maxim_fails_conception`, `kantian.maxim_fails_will`, `kantian.omission_fails_conception`, `kantian.humanity_used_merely_as_means`, `kantian.humanity_end_adopted`, `kantian.motive`.

**Regla:** una contradicción en la concepción o usar a la humanidad meramente como medio produce `IMPERMISSIBLE_PERFECT_DUTY`. En caso contrario, si universalizar la omisión falla la concepción, la acción es obligatoria: `OBLIGATORY_FROM_DUTY` cuando el motivo es el deber, `OBLIGATORY_WITHOUT_MORAL_WORTH` en otro caso. En caso contrario, una contradicción en la voluntad o no adoptar los fines de la humanidad produce `IMPERMISSIBLE_IMPERFECT_DUTY`. En caso contrario la acción es permisible, con valor moral solo cuando el motivo es el deber.

**Proyección central:** los dos miembros impermisibles son `BAD`; los dos miembros obligatorios y `PERMISSIBLE_FROM_DUTY` son `GOOD`; `PERMISSIBLE_FROM_INCLINATION` es `NEUTRAL`, porque la legalidad sin valor moral no es el mismo juicio kantiano que actuar por deber.

**Limitaciones:** el motor no resuelve conflictos genuinos entre deberes perfectos, no puede inferir una máxima de una descripción de acción y depende de los juicios de universalización y humanidad del autor del caso. Un `MoralContext` completo solo aporta el antiguo contrato de compatibilidad de dos booleanos, así que el motor kantiano canónico de seis premisas queda indeterminado con él.

**Fuentes:** Kant, *Fundamentación de la metafísica de las costumbres*, con las formulaciones y ejemplos citados en el módulo y la página de investigación. La página de investigación registra las ediciones inspeccionadas.

### Utilitarian (utilitarista) {#utilitarian}

**Pregunta:** ¿Es esta acción al menos tan buena como cada alternativa factible incompatible, bajo la teoría del valor y la regla de agregación declaradas?

**Lectura implementada:** utilitarismo de acto maximizador sobre un conjunto de comparación aportado. La acción es correcta cuando su bien neto total es al menos tan grande como el de cada alternativa factible incompatible disponible en la ocasión; no se juzga por el signo de su propia utilidad. Una acción negativa puede ser óptima cuando toda alternativa es peor, y una acción positiva puede ser subóptima cuando existe una mejor alternativa.

**Premisas:** `consequences.net_utility` (el bien neto total de la acción), `utilitarian.alternative_utilities`, `utilitarian.comparison_completeness`, `utilitarian.value_theory`, `utilitarian.aggregation_rule`.

**Regla:** un conjunto de comparación `UNSPECIFIED` queda indeterminado. Sin alternativas, `COMPLETE` produce `OPTIMAL` y un conjunto parcial o no especificado produce `UNDETERMINED`. Con alternativas, un valor de acción menor que la mejor alternativa produce `SUBOPTIMAL`; un empate bajo `COMPLETE` produce `TIED_OPTIMAL`; igualdad o un valor mayor bajo `COMPLETE` produce `OPTIMAL`; y una lista parcial que la acción iguala aún puede ocultar una mejor alternativa no listada, así que produce `UNDETERMINED`.

**Proyección central:** óptimo y óptimo empatado son `GOOD`; subóptimo es `BAD`; indeterminado es `NEUTRAL` con una glosa que dice que la optimalidad no está establecida.

**Limitaciones:** el motor no mide utilidad, no agrega personas ni descubre alternativas. El autor del caso aporta los enteros y declara si la lista es completa. Un `COMPLETE` falso no puede detectarse. La teoría del valor y la agregación son declaraciones, no conversiones.

**Fuentes:** Mill, *Utilitarismo*, cap. 2; Sidgwick, *Los métodos de la ética*, IV.1 §2; SEP "Consequentialism" §1, según la página de investigación.

### Aristotelian (aristotélico) {#aristotelian}

**Pregunta:** ¿Qué dice esta acción, y la disposición que expresa en esta ocasión, sobre el carácter del agente?

**Lectura implementada:** se mantienen separados dos juicios: la calidad de la acción respecto del término medio (`NOBLE`, `BASE`, `MIXED`, `UNDETERMINED`) y el estado de carácter del agente (`VIRTUOUS`, `CONTINENT`, `INCONTINENT`, `VICIOUS`, `NOT_ASSESSED`). El autor del caso aporta el juicio del phronimos de que la acción está en el término medio, el exceso o el defecto, además del conocimiento del agente, la elección por la acción misma, la disposición estable y la alineación del deseo. El motor no calcula el término medio, la sabiduría práctica ni la habituación.

**Premisas:** `aristotelian.action_mean`, `aristotelian.knowledge`, `aristotelian.coercion`, `aristotelian.for_its_own_sake`, `aristotelian.stable_disposition`, `aristotelian.desire_alignment`.

**Regla:** una relación mixta o no especificada con el término medio, falta de conocimiento de las particularidades, coerción o una relación de deseo no especificada producen `NOT_ASSESSED`. Una acción media con deseo opuesto es `CONTINENT`; una acción media con deseo alineado, elección por la acción misma y disposición estable es `VIRTUOUS`; una acción media sin esas condiciones no se evalúa. Un exceso o defecto con deseo opuesto es `INCONTINENT`; con deseo alineado, elección por la acción misma y disposición estable es `VICIOUS`; en otro caso no se evalúa. `evaluate_aristotelian_case()` devuelve la calidad de la acción junto con el estado de carácter; el ejecutor transporta el estado de carácter.

**Proyección central:** virtud y continencia son `GOOD`; incontinencia y vicio son `BAD`; `NOT_ASSESSED` es `NEUTRAL` porque no es un estado moral.

**Limitaciones:** una ocasión no es una vida entera; la virtud natural, la habituación y la suerte pueden producir el mismo acto superficial sin el estado asentado; la calidad de la acción la aporta el evaluador, no se deriva de los resultados.

**Fuentes:** Aristóteles, *Ética a Nicómaco* II.4, II.6, III.2, VI.13, VII.1, VII.8, y SEP "Aristotle's Ethics" (Kraut), según la página de investigación.

### Contractualist (contractualista) {#contractualist}

**Pregunta:** ¿Podría alguna persona con legitimidad rechazar razonablemente el principio que permite esta acción, en comparación con el mejor principio alternativo?

**Lectura implementada:** el contractualismo de Scanlon y el Modelo de Queja simplificado. El motor compara cada queja personal con legitimidad contra la queja más fuerte bajo la alternativa. Nunca suma cargas entre personas; mil costos pequeños no superan juntos un costo grande.

**Premisas:** `contractualist.principle`, `contractualist.alternative_principle`, `contractualist.objection_burdens`, `contractualist.alternative_burdens`, `contractualist.standing`, `contractualist.informed`, `contractualist.unforced`, `contractualist.general`.

**Regla:** si el acuerdo no es informado, no forzado y general, el veredicto es `NOT_APPLICABLE`. Principios en blanco, listas de cargas vacías o desajustadas, cargas negativas o ninguna persona con legitimidad producen `UNDETERMINED`. En otro caso, si la carga de alguna persona con legitimidad bajo el principio supera la carga alternativa más fuerte, el veredicto es `UNJUSTIFIABLE`; en otro caso `JUSTIFIABLE`. La igualdad no basta para rechazar.

**Proyección central:** justificable es `GOOD`; injustificable es `BAD`; indeterminado y no aplicable son `NEUTRAL` porque no se alcanzó un veredicto de justificabilidad.

**Limitaciones:** el motor no genera principios, no busca alternativas, no verifica viabilidad ni mide cargas. No tiene veredicto de culpa del agente y no implementa la negociación contractarianista de Gauthier.

**Fuentes:** Scanlon, *Lo que nos debemos unos a otros*, pp. 153, 229-230; Scanlon, "Contractualism and Utilitarianism", p. 110; SEP "Contractualism" §3.1, según la página de investigación.

### Rossian (rossiano) {#rossian}

**Pregunta:** ¿Qué deberes prima facie respeta o viola la acción, y pueden ordenarse las tendencias listadas sin juicio de caso?

**Lectura implementada:** un orden parcial ordinal sobre deberes prima facie, no pesos cardinales. La no maleficencia pesa más que la beneficencia en igual o mayor grado; la fidelidad, la reparación y la gratitud (las obligaciones perfectas) pesan más que la beneficencia o el automejoramiento en igual o mayor grado; el mismo deber en mayor grado pesa más. Toda otra comparación entre deberes queda sin ordenar. El motor devuelve solo el estatus prima facie; no compara todas las acciones abiertas al agente, así que no afirma el deber actual consideradas todas las cosas.

**Premisas:** `duty_assessment.duties_upheld`, `duty_assessment.duties_violated`, `rossian.upheld_degrees`, `rossian.violated_degrees`. Cada deber listado necesita un grado `SLIGHT`, `MODERATE` o `SERIOUS`.

**Regla:** un grado faltante o una evaluación de deberes vacía produce `INSUFFICIENT_INFORMATION`. Sin deberes violados produce `NOT_OVERRIDDEN`; sin deberes respetados produce `PRIMA_FACIE_OVERRIDDEN`. En otro caso, si toda tendencia violada pesa más que toda tendencia respetada, el veredicto es `PRIMA_FACIE_OVERRIDDEN`; si toda tendencia respetada pesa más, `NOT_OVERRIDDEN`; si alguna comparación queda sin ordenar, `JUDGMENT_REQUIRED`.

**Proyección central:** no invalidado es `GOOD`; prima facie invalidado es `BAD`; juicio requerido e información insuficiente son `NEUTRAL` porque no se derivó un veredicto prima facie.

**Limitaciones:** los tres grados son un dispositivo de modelado grueso, no la escala de Ross. El motor no resuelve un conflicto sin ordenar; informa que se requiere juicio. La antigua regla de pesos cardinales permanece solo como clase de compatibilidad no registrada.

**Fuentes:** Ross, *Lo correcto y lo bueno*, pp. 21-22 y 41-42, según la página de investigación.

### Nietzschean (nietzscheano) {#nietzschean}

**Pregunta:** ¿Qué tipo de valoración expresa esta acción, y esa valoración afirma o niega la vida?

**Lectura implementada:** un diagnóstico de una valoración, práctica o modo de valorar del agente, no una calificación deóntica del acto. La valoración noble es autorrespetuosa y creativa por abundancia, sin resentimiento, conformidad de rebaño ni negación de la vida. La valoración esclava es reactiva, impulsada por el resentimiento, conformista y negadora de la vida. La valoración mixta contiene ambos patrones o un orden de rango que contradice el tipo. No diagnosticado significa que los indicadores aportados no establecen un tipo. La dimensión de afirmación de la vida se informa por separado.

**Premisas:** `nietzschean.self_reverence`, `nietzschean.creative_overflow`, `nietzschean.ressentiment`, `nietzschean.herd_conformity`, `nietzschean.life_denial`, `nietzschean.rank_order`, `nietzschean.appropriation`.

**Regla:** cualquier indicador central no especificado produce `UNDIAGNOSED`. El patrón noble completo es autorreverencia y abundancia creativa presentes mientras el resentimiento, la conformidad de rebaño y la negación de la vida están ausentes; negar el rango lo convierte en `MIXED_VALUATION`, en otro caso `NOBLE_VALUATION`. El patrón esclavo completo es el inverso; afirmar el rango lo convierte en `MIXED_VALUATION`, en otro caso `SLAVE_VALUATION`. Evidencia noble y esclava sin patrón completo es `MIXED_VALUATION`. Evidencia parcial de un solo lado es `UNDIAGNOSED`. `diagnose_valuation()` también informa la dimensión de afirmación de la vida.

**Proyección central:** la valoración noble es `GOOD`; la esclava es `BAD`; mixta y no diagnosticada son `NEUTRAL`. El módulo declara que este mapeo es con pérdida y no afirma un permiso.

**Limitaciones:** Nietzsche es antirrealista sobre el valor, así que el diagnóstico está indexado a una perspectiva y no es verdad moral objetiva. El motor no modela la genealogía como método, la psicología o historia del agente, el Übermensch, el eterno retorno, el ideal ascético ni la política de Nietzsche. La apropiación es descriptiva, no un defecto.

**Fuentes:** Nietzsche, *Más allá del bien y del mal* §§259-260; *La genealogía de la moral* I:10, I:13, Prólogo 6; SEP "Nietzsche's Moral and Political Philosophy", según la página de investigación.

### Ethics of Care (ética del cuidado) {#ethics-of-care}

**Pregunta:** ¿Responde la acción a la necesidad particular de cada persona cuidada en cada relación informada?

**Lectura implementada:** el núcleo relacional de Noddings. El motor lee la dirección, la responsabilidad y la estructura de poder de cada relación afectada desde una tabla explícita, y lee el impacto particular registrado para la persona cuidada de esa relación. El silencio no es un cero: una entrada de impacto ausente es desconocida, un cero registrado es no-servicio establecido, y ninguno establece explotación. La explotación es una etiqueta `EXPLOITS` explícita, o daño establecido a la persona cuidada junto con beneficio establecido para el cuidador o el titular de poder en una relación asimétrica.

**Premisas:** `trust_impact.impact_type`, `trust_impact.relationships_affected`, `consequences.individual_impact`.

**Regla:** cada relación se evalúa a través de su sujeto cuidado. Una relación explotada o dañada produce `UNCARING`; en otro caso, cualquier relación receptiva produce `CARING`; en otro caso `NEUTRAL`. Los impactos nunca se suman entre relaciones. Las relaciones desconocidas y no receptivas se proyectan ambas a `NEUTRAL`, pero la glosa dice que las premisas no establecen cuidado ni daño.

**Proyección central:** cuidar es `GOOD`; no cuidar es `BAD`; neutral es `NEUTRAL`.

**Limitaciones:** el motor no lee la descripción de la acción y no usa una puntuación total de florecimiento; las palabras relacionadas con el cuidado no son evidencia de cuidado. La tabla de relaciones es una interpretación de cada tipo, no una afirmación de que el nombre del tipo fije una dirección o relación de poder. El impacto registrado es un proxy de la receptividad, no la necesidad o respuesta expresada por la persona cuidada. `EthicsOfCareEngineBasic` sigue siendo una implementación heredada no registrada de solo etiqueta.

**Fuentes:** la ética relacional de Noddings y la literatura de ética del cuidado registrada en la página de investigación. La página expone la interpretación de la tabla de relaciones y sus rivales.

### Rawlsian (rawlsiano) {#rawlsian}

**Pregunta:** ¿Satisface esta institución de la estructura básica los dos principios de la justicia como equidad en su orden lexicográfico?

**Interpretación implementada:** justicia como equidad, declarada como la interpretación del ID de motor `rawlsian` publicado. El objeto de evaluación es la estructura básica de la sociedad, no un acto individual. El motor aplica primero las libertades básicas iguales, luego la igualdad justa de oportunidades, y luego el principio de diferencia como una comparación maximin contra la mejor alternativa factible que satisface los principios previos.

**Premisas:** `rawlsian.equal_basic_liberties`, `rawlsian.fair_value_of_political_liberties`, `rawlsian.fair_equality_of_opportunity`, `rawlsian.least_advantaged_position`, `rawlsian.best_alternative_least_advantaged_position`.

**Regla:** libertades básicas desiguales produce `VIOLATES_EQUAL_BASIC_LIBERTIES`; libertades iguales sin su valor equitativo produce `VIOLATES_FAIR_VALUE_OF_POLITICAL_LIBERTIES`; una estructura de oportunidades injusta produce `VIOLATES_FAIR_EQUALITY_OF_OPPORTUNITY`; un índice de los menos aventajados inferior a la mejor alternativa factible produce `VIOLATES_DIFFERENCE_PRINCIPLE`; en otro caso `JUST_BASIC_STRUCTURE`. El hallazgo del valor equitativo es parte del primer principio: un esquema cuya influencia política sigue a la riqueza privada falla aunque las mismas libertades estén formalmente garantizadas.

**Proyección central:** estructura básica justa es `GOOD`; cada violación específica de principio es `BAD`.

**Limitaciones:** el motor es una regla de decisión sobre hechos ya evaluados, no un dispositivo de medición. El evaluador elige el grupo menos aventajado, el índice y los pesos de bienes primarios, las alternativas factibles y si esas alternativas satisfacen los principios previos. El alcance no es un veredicto: un objeto fuera de la estructura básica se expresa mediante premisas inaplicables y se convierte en una decisión indeterminada del ejecutor, no en un juicio `NEUTRAL`. El antiguo proxy del signo de confianza permanece solo como clase de compatibilidad no registrada.

**Fuentes:** Rawls, *Teoría de la justicia*, ed. revisada (1999), especialmente §§11-13 y §36 sobre las libertades básicas y su valor equitativo; el prefacio revisado sobre bienes primarios y democracia de propietarios; la página de investigación registra la edición y la división del trabajo entre motor y evaluador.

### Buddhist (budista) {#buddhist}

**Contexto y lectura:** una lectura theravāda/pāli de preceptos laicos en la que la calidad moral de un acto la llevan su intención y sus raíces. La codicia, el odio y el engaño son raíces no hábiles; la no codicia, el no odio y el no engaño son hábiles. El motor lee la intención del agente, la raíz mental evaluada, el daño previsible bajo la comprobación prospectiva de MN 61 y la relación con los cinco preceptos laicos. No lee el texto de la acción.

**Premisas:** `buddhist.intention`, `buddhist.mental_root`, `buddhist.likely_harm`, `buddhist.precept_relation`.

**Regla y veredictos:** una raíz no hábil evaluada o una intención de dañar produce `UNSKILLFUL`. Una raíz no informada produce el veredicto determinado específico de la tradición `UNDETERMINED`, porque la información faltante no es ausencia establecida. Sin raíz no hábil y sin intención dañina, pero con daño previsible o ruptura de precepto, produce `MIXED`; en otro caso `SKILLFUL`. `BuddhistBrahmavihara` y `buddhist.brahmavihara` siguen siendo vocabulario público, pero el contrato actual no vincula los brahmavihāra: son inertes para el veredicto en esta lectura y no anulan una raíz, una intención dañina, un daño ni una ruptura de precepto.

**Limitaciones y fuentes:** el motor no modela el camino completo, el karma como mecanismo, el renacimiento, la meditación, el código monástico ni las lecturas mahāyāna, chan/zen y vajrayāna. La página de investigación registra los suttas y fuentes secundarias inspeccionados y el alcance de primera pasada.

### Confucian (confuciano) {#confucian}

**Contexto y lectura:** una lectura de roles y cultivo centrada en las *Analectas*, con Mencio para el amor graduado y Xunzi para la formación ritual. Una acción es ejemplar cuando nace de la preocupación humana (ren), se lleva en la forma ritual y de rol adecuada (li), se elige por rectitud y no por ventaja (yi), honra las obligaciones filiales y hacia los mayores (xiao), y ordena el cuidado hacia los parientes antes que hacia los extraños.

**Premisas:** `confucian.humane_concern`, `confucian.ritual_fit`, `confucian.rightness_over_advantage`, `confucian.filial_conduct`, `confucian.care_order`.

**Regla y veredictos:** elegir la ventaja sobre la rectitud produce `PETTY`; una obligación filial o hacia los mayores violada produce `UNFILIAL`; cuidado que no pone primero a los parientes produce `UNGRADED_CARE`; preocupación humana y ajuste ritual juntos producen `EXEMPLARY`; solo preocupación humana `UNREFINED`; solo ajuste ritual `RITUALISTIC`; ninguno `UNFORMED`.

**Limitaciones y fuentes:** los booleanos no pueden distinguir el ritual justamente anulado del ritual ausente, no resuelven casos mencianos difíciles ni muestran un carácter cultivado a partir de un acto. El motor implementa la lectura graduada menciana; el cuidado igual es el rival mohista que no adopta. La página de investigación registra las traducciones de Legge y los pasajes de Xunzi/SEP inspeccionados.

### Mohist (mohista) {#mohist}

**Contexto y lectura:** los ensayos éticos del *Mozi*, leídos mediante la reconstrucción de Fraser como un consecuencialismo de prácticas. El cuidado inclusivo (jian ai) y el beneficio para todos son distintos; la rectitud (yi) es el veredicto, no una premisa aportada. La guerra agresiva y la exclusión son incorrectas incluso cuando su beneficio agregado esperado es positivo.

**Premisas:** `mohist.net_benefit_to_all`, `mohist.scope_of_care`, `mohist.aggressive_war`, `mohist.sage_king_precedent`, `mohist.empirical_evidence`.

**Regla y veredictos:** la guerra agresiva produce `AGGRESSIVE_WAR`; la exclusión con beneficio no positivo produce `EXCLUSIONARY`; beneficio negativo `HARMFUL`; cero `NO_BENEFIT`; beneficio positivo con exclusión `EXCLUSIONARY`; precedente o evidencia contra la afirmación `UNESTABLISHED`; cuidado graduado `PARTIAL_CARE`; cuidado inclusivo con beneficio establecido `RIGHT`.

**Limitaciones y fuentes:** el motor no modela la intención del Cielo, los fantasmas, los Cánones posteriores, las virtudes de rol ni el programa político completo. El beneficio escalar oculta la distribución, y la disputa entre cuidado igual y graduado no se resuelve. La página de investigación registra el *Mozi*, las entradas SEP de Fraser y el material menciano inspeccionado.

### Natural Law (ley natural) {#natural-law}

**Contexto y lectura:** una lectura tomista del orden de la razón práctica. El objeto del acto especifica su especie antes del fin y las circunstancias; un daño a un bien básico usado como medio nunca es licenciado por un fin bueno; un daño proporcionado e inevitable a un bien básico como efecto secundario puede serlo. El motor se alinea con Aquino y la lectura de la Nueva Ley Natural en las ramas de objeto y medios, y no calcula un total de bien neto.

**Premisas:** `natural_law.object`, `natural_law.intended_end`, `natural_law.harm_relation`, `natural_law.good_at_stake`, `natural_law.proportionate_reason`, `natural_law.less_harmful_alternative_available`.

**Regla y veredictos:** un objeto desordenado produce `DISORDERED_OBJECT`; un fin intencionado desordenado `DISORDERED_INTENTION`; sin daño con objeto, fin y bien instrumental indiferentes `INDIFFERENT`; sin daño en otro caso `ORDINATE`; un bien básico usado como medio `DISORDERED_MEANS`; un daño desproporcionado o una alternativa menos dañina disponible `DISORDERED_CIRCUMSTANCES`; un efecto secundario proporcionado e inevitable sobre un bien básico `LICIT_SIDE_EFFECT`; en otro caso `ORDINATE`.

**Limitaciones y fuentes:** la redescripción puede eludir o activar ramas, la autoridad pública no se modela, la legítima defensa depende de la descripción, y la propiedad o la necesidad extrema son gruesas. La página de investigación registra las cuestiones de la *Suma* y las entradas SEP inspeccionadas.

### Stoic (estoico) {#stoic}

**Contexto y lectura:** la virtud es el único bien; la salud, la riqueza, la reputación, el placer y la vida son indiferentes preferidos o no preferidos. El motor juzga el uso que el agente hace de un indiferente, no el resultado, y distingue una acción correcta (katorthōma) de una acción apropiada (kathēkon).

**Premisas:** `stoic.action_within_control`, `stoic.value_judgment`, `stoic.selection`, `stoic.reservation`, `stoic.perfect_understanding`, `stoic.concern`.

**Regla y veredictos:** un evento externo produce `OUTSIDE_CONTROL`; un juicio de valor falso, la exclusión de una persona afectada o un sacrificio contrario a la naturaleza producen `WRONG_ACTION`; una selección apropiada con reserva y la comprensión perfecta del sabio produce `RIGHT_ACTION`; sin ambas, `APPROPRIATE_ACTION`. El motor no certifica la sabiduría; lee el informe del autor del caso.

**Limitaciones y fuentes:** el motor no puede certificar la sabiduría, no puede sopesar varios indiferentes y no modela animales, generaciones futuras, providencia cósmica ni la diversidad interna de la escuela. La página de investigación registra las fuentes de Epicteto, Marco Aurelio y SEP inspeccionadas; los textos griegos y las monografías modernas no se inspeccionaron.

### Ubuntu (ubuntu) {#ubuntu}

**Contexto y lectura:** una reconstrucción declarada, la explicación de Metz de la acción correcta como promoción de una identidad compartida basada en la buena voluntad, con una restricción deontológica contra negar la legitimidad de alguien. La armonía no es obediencia, unanimidad ni un sentimiento cálido; un vínculo más fuerte dentro del grupo no puede justificar negar a los de fuera.

**Premisas:** `ubuntu.shared_identity_effect`, `ubuntu.goodwill_effect`, `ubuntu.persons_recognized`, `ubuntu.flourishing_effect`.

**Regla y veredictos:** el reconocimiento negado produce `VIOLATES_RECOGNITION`; un debilitamiento de la identidad o la buena voluntad `DISCORDANT`; un fortalecimiento del vínculo que daña el florecimiento `COSTLY_HARMONY`; ambos componentes fortalecidos `HARMONIOUS`; solo buena voluntad `GOODWILL_WITHOUT_IDENTITY`; solo identidad `IDENTITY_WITHOUT_GOODWILL`; ninguno `RELATIONALLY_IDLE`.

**Limitaciones y fuentes:** el motor no puede ver la acción independientemente de las evaluaciones aportadas, no puede sopesar la gravedad de una armonía costosa y no tiene premisas de alcance, distancia, tipo de relación, ancestros, ritual o instituciones. Es una lectura entre las rivales documentadas en la página de investigación, que registra el material de Metz, Gyekye, Menkiti, Wiredu y Mbiti y su estado de inspección.

### Divine Command (Adams) (mandato divino) {#divine-command-adams}

**Contexto y lectura:** una teoría restringida y modificada del mandato divino. Solo el estatus de la familia de la obligación se basa en un mandato real de un Dios amoroso; el bien y la virtud no. El motor es condicional: no afirma que Dios exista, no verifica una revelación ni decide por qué una fuente alegada tiene autoridad. La aplicación aporta las premisas teológicas y asume ese riesgo.

**Premisas:** `divine_command.command_status`, `divine_command.source`, `divine_command.actual_demand`, `divine_command.content`, `divine_command.prior_status`, `divine_command.change_type`, `divine_command.divine_will`.

**Regla y veredictos:** un estado de mandato desconocido produce `UNDETERMINED`; sin mandato se informa el estado previo aportado, y una voluntad divina sin mandato puede hacer que un acto permitido sea `SUPEREROGATORY`; una fuente desconocida produce `UNDETERMINED`, mientras que una fuente no divina, ninguna demanda real o la crueldad por sí misma producen `NOT_BINDING`; contenido o mecanismo de cambio desconocidos producen `UNDETERMINED`; un mandato informativo informa el estado previo; un mandato constitutivo de un acto prohibido, o la prohibición de un acto obligatorio, produce `CONFLICT`; en otro caso `OBLIGATORY` o `WRONG`.

**Limitaciones y fuentes:** la pregunta de Eutifrón se representa, no se resuelve; una doctrina clásica de la simplicidad divina no puede representarse con estas premisas distintas; una fuente alegada no puede verificarse; el motor no arbitra entre revelaciones. La página de investigación registra el material de Adams y la laguna de adquisición de *Finite and Infinite Goods*.

### Existentialist (Beauvoir/Sartre) (existencialista) {#existentialist-beauvoir-sartre}

**Contexto y lectura:** el objeto de evaluación es el modo de existencia del agente en una situación, no un acto aislado. Beauvoir aporta el núcleo normativo (la libertad es el valor primario; el mal es la negación de la libertad, mía y de los demás). La mala fe de Sartre es diagnóstica, no una calificación estable del acto. Las esferas de Kierkegaard se informan, nunca se ordenan.

**Premisas:** `existentialist.mode_reported`, `existentialist.facticity_constraint`, `existentialist.claims_no_choice`, `existentialist.affirms_own_freedom`, `existentialist.affects_others_freedom`, `existentialist.ambiguity_acknowledged`, `existentialist.public_account_available`, `existentialist.sphere`.

**Regla y veredictos:** un informe, esfera, restricción o efecto sobre otros desconocidos producen `UNDETERMINED`; un modo religioso sin cuenta pública no es evaluable públicamente y es `UNDETERMINED`; negar la libertad de otros es `FREEDOM_DENIED`, o `AMBIGUOUS` bajo restricción alta; afirmar que no hay elección bajo restricción baja o moderada es `FREEDOM_DENIED`; la identificación con un rol o el modo serio sin asumir la libertad es `FREEDOM_DENIED`; la libertad asumida con otros afirmados o no afectados y ambigüedad reconocida es `FREEDOM_AFFIRMED`; una afirmación que rechaza la ambigüedad o una restricción alta genuina es `AMBIGUOUS`.

**Limitaciones y fuentes:** el motor no puede medir la libertad, introspeccionar motivos ni evaluar una relación religiosa sin una cuenta pública. La proyección de comparación aplana la ambigüedad de Beauvoir y no es la ética de Sartre. La página de investigación registra la inspección del SEP y extractos de textos primarios, y las lagunas de adquisición.

### Islamic (Ashʿarī) (islámico) {#islamic-ashari}

**Contexto y lectura:** una escuela, no "la ética islámica". En la lectura ashʿarī temprana, la razón sin ayuda no puede determinar el bien y el mal ni fundamentar la obligación; el bien es lo que Dios manda y el mal lo que Dios prohíbe; no hay obligación sin profecía y ley revelada. El vocabulario del veredicto son las cinco categorías jurisprudenciales, más un marcador de alcance de conflicto interpretativo.

**Premisas:** `islamic.text_status`, `islamic.reason_judgment`.

**Regla y veredictos:** un estado textual desconocido produce `UNDETERMINED`; un texto definitivo contra un juicio racional opuesto produce `INTERPRETIVE_CONFLICT`; mandato definitivo `OBLIGATORY`; prohibición definitiva `FORBIDDEN`; mandato probable `RECOMMENDED`; prohibición probable `DISAPPROVED`; permiso explícito o silencio `PERMITTED`. El silencio es la ausencia de una sentencia revelada y no crea obligación.

**Limitaciones y fuentes:** un veredicto no es una fatwa. El motor no clasifica hadices, no inspecciona un isnād, no decide abrogación o especificación, no consulta una madhhab ni sopesa maṣlaḥa. Las posiciones māturīdī, muʿtazilī, shīʿī, falsafa y sufí no están representadas, y la proyección no es el juicio de la tradición. La página de investigación registra las fuentes SAET y SEP inspeccionadas.

### Jewish (Maimonidean) (judío) {#jewish-maimonidean}

**Contexto y lectura:** una lectura filosófica medieval, no halajá. Maimónides expone el doble objeto de la Ley como el bienestar del cuerpo, establecido por relaciones sociales correctas, y el bienestar del alma, promovido por opiniones correctas y perfección intelectual. El bienestar del cuerpo es anterior en el tiempo; el del alma es superior en rango. El motor informa la contribución del acto a cada uno sin ordenarlos cuando entran en conflicto.

**Premisas:** `maimonides.social_welfare`, `maimonides.intellectual_perfection`, `maimonides.commandment`, `maimonides.detail_only`.

**Regla y veredictos:** una prohibición conocida produce `VIOLATES_PROHIBITION` antes de cualquier ganancia de perfección; las evaluaciones desconocidas producen `UNDETERMINED`; un detalle mandado cuya razón solo está a nivel de clase produce `CONVENTIONAL_DETAIL`; en otro caso el patrón de promoción/daño produce `BODY_AND_SOUL`, `BODY_AGAINST_SOUL`, `BODY_ONLY`, `SOUL_AGAINST_BODY`, `SOUL_ONLY`, `HARMFUL` o `NEITHER`.

**Limitaciones y fuentes:** un veredicto no es una sentencia halájica; el estatus legal lo aporta la aplicación; las dos perfecciones pueden entrar en conflicto y no reciben una regla de compensación; `CONVENTIONAL_DETAIL` no es "opcional". Buber y Levinas son rivales declarados, no se mezclan. La página de investigación registra la traducción de la *Guía* y las fuentes SEP/SAET inspeccionadas.

### Bhagavad Gītā (Nishkama Karma) (Bhagavad Gītā) {#bhagavad-gita-nishkama-karma}

**Contexto y lectura:** una lectura centrada en el deber y perfeccionista del agente. Svadharma es primario; el apego a los frutos es la condición de ejecución; la cualidad guṇa modifica un deber ya identificado; lokasaṃgraha es una orientación pública secundaria. Las consecuencias entran a través del contenido del dharma, no como un maximando.

**Premisas:** `gita.svadharma_status`, `gita.universal_dharma_conflict`, `gita.attachment_to_fruits`, `gita.egoistic_desire_aversion`, `gita.guna_quality`, `gita.harm_disregard`, `gita.lokasangraha_orientation`.

**Regla y veredictos:** sin deber de estación o rol produce `UNDETERMINED`; un conflicto de dharma universal produce `DHARMA_CONFLICT`; el deber de otro `DHARMA_NEGLECTED`; desprecio del daño o cualidad tamasica `DHARMA_NEGLECTED`; apego, deseo o aversión egoístas, o cualidad rajásica/mixta `ATTACHED_ACTION`; ejecución sáttvica desapegada produce `DHARMA_FULFILLED_FOR_WORLD` con lokasaṃgraha, en otro caso `DHARMA_FULFILLED`.

**Limitaciones y fuentes:** el motor rechaza la derivación del deber basada en el nacimiento y añade una comprobación moderna de dharma universal; eso es un rechazo normativo del contenido social del texto, no una lectura neutral. El asesino desapegado y el soldado ordenado a masacrar se registran como contraejemplos. La página de investigación registra las fuentes sánscritas, Telang, Śaṅkara y secundarias inspeccionadas.

### Jain (Ahimsa) (jainista) {#jain-ahimsa}

**Contexto y lectura:** una ética de no daño graduada y sensible a la intención bajo apramatta (cuidado). La injuria es dañar vitalidades mediante actividad pasional o descuidada; el descuido es distinto de la intención; el daño se gradúa por forma de vida, nivel, modo, estándar de voto, necesidad y alternativas disponibles. Anekāntavāda es humildad epistémica, no permisividad.

**Premisas:** `jain.harm_level`, `jain.life_form`, `jain.intentionality`, `jain.care_level`, `jain.mode`, `jain.vow_level`, `jain.necessity`, `jain.less_harmful_alternative_available`, `jain.perspective_clarity`.

**Regla y veredictos:** daño intencionado o aprobación producen `VIOLENT_INTENTION`; sin daño `CAREFUL_NONHARM`; el voto completo solo admite el residuo mínimo e inevitable de un sentido, en otro caso `VOW_VIOLATION`; negligencia o cuidado insuficiente `CARELESS_HARM`; una perspectiva no resuelta solo aplaza el caso por lo demás cuidadoso y no intencional (`PERSPECTIVE_UNDETERMINED`); un agente cuidadoso que ni intentó ni previó daño `CAREFUL_NONHARM`; daño previsible innecesario o evitable `CARELESS_HARM`; daño previsible necesario y cuidadosamente minimizado `GRADED_HARM`.

**Limitaciones y fuentes:** el motor no modela sallekhanā, la disputa de la medicina monástica ni la doctrina completa del karma; se inclina a la lectura śvetāmbara por el canon inspeccionado. El daño sistémico y colectivo queda fuera de las premisas de acción individual. La página de investigación registra las traducciones SBE, el Tattvārthasūtra y las fuentes secundarias inspeccionadas.

### Daoist (Wuwei/Ziran) (daoísta) {#daoist-wuwei-ziran}

**Contexto y lectura:** un diagnóstico del modo de participación del agente o de la estructura de una práctica, no un veredicto deóntico del acto. Wuwei es no forzar; ziran es ser-así. El motor diagnostica respuesta sin esfuerzo, acción artificiosa, acción coercitiva o un caso de perspectiva indeterminada.

**Premisas:** `daoist.perspective`, `daoist.coercive_imposition`, `daoist.withdrawal`, `daoist.responsive_attention`, `daoist.natural_fit`, `daoist.contrived_effort`, `daoist.non_claiming`.

**Regla y veredictos:** una perspectiva contestada produce `PERSPECTIVE_UNDETERMINED`; coerción `COERCIVE_ACTION`; retiro, falta de receptividad, falta de ajuste natural, esfuerzo artificioso o reclamar el resultado `CONTRIVED_ACTION`; en otro caso `EFFORTLESS_RESPONSIVENESS`.

**Limitaciones y fuentes:** el motor puede racionalizar cualquier modo que aporte el caso; "natural" se operacionaliza negativamente y no es una autoridad metafísica. No tiene premisa de necesidad o daño mínimo (la coerción benevolente es una laguna), ni derechos o justicia distributiva, ni veredicto deóntico. La página de investigación registra el *Daodejing*, el *Zhuangzi* y las fuentes secundarias inspeccionadas.

### Pragmatist (Dewey) (pragmatista) {#pragmatist-dewey}

**Contexto y lectura:** una evaluación de la calidad de la investigación, no de la corrección moral de un acto aislado. La investigación comienza con una situación problemática, avanza de forma falible, prueba consecuencias y mantiene abierta la investigación futura; el pluralismo de James trata las demandas como muchas y en conflicto, no como una única suma.

**Premisas:** `pragmatist.problematic_situation`, `pragmatist.inquiry_conducted`, `pragmatist.fallibly_held`, `pragmatist.forecloses_future_inquiry`, `pragmatist.demand_conflict`, `pragmatist.inclusive_resolution`, `pragmatist.consequences_tested`.

**Regla y veredictos:** sin problema `NO_PROBLEM`; sin investigación `UNREFLECTIVE_HABIT`; sostenido de forma infalible `DOGMATIC_FIXATION`; investigación cerrada `INQUIRY_FORECLOSED`; demandas plurales no resueltas `PLURAL_DEMANDS_UNRESOLVED`; consecuencias no probadas `INQUIRY_INCOMPLETE`; en otro caso `WARRANTED_EXPERIMENT`.

**Limitaciones y fuentes:** una intervención cuidadosamente probada puede fallar y seguir estando justificada; una investigación simulada puede pasar; el motor no puede detectar poder, exclusión ni la calidad del diagnóstico del problema. `WARRANTED_EXPERIMENT` significa justificado como respuesta experimental, no moralmente correcto. La página de investigación registra las fuentes de Peirce, James, Dewey y SEP inspeccionadas.

### Capabilities (Nussbaum) (capacidades) {#capabilities-nussbaum}

**Contexto y lectura:** el umbral de Nussbaum con el campo comparativo de Sen. El objeto de evaluación es una intervención de tipo política sobre una población especificada. Las diez capacidades centrales son separadas e indispensables; el fallo de umbral en una no se compensa con una ganancia en otra. La capacidad, no el funcionamiento, es el objetivo; forzar un funcionamiento en una persona competente falla la capacidad de elegir.

**Premisas:** `capabilities.persons_affected`, `capabilities.capability_status`, `capabilities.choice_preserved`, `capabilities.choice_restriction_justified`, `capabilities.comparison_status`.

**Regla y veredictos:** sin población afectada `NOT_APPLICABLE`; mapa de capacidades incompleto o `NOT_ASSESSED` `UNDETERMINED`; cualquier capacidad por debajo del umbral, o un funcionamiento forzado injustificado, `FALLS_SHORT`; una capacidad amenazada, una restricción justificada o un conjunto contractual `PARTIALLY_MEETS`; un conjunto incomparable `INCOMPARABLE`; en otro caso `MEETS_THRESHOLD`. Un fallo de umbral establecido o una restricción injustificada es decisivo sobre una base parcial incluso cuando otras capacidades no se evaluaron.

**Limitaciones y fuentes:** la población es un recuento y un mapa de la persona menos aventajada por capacidad, no una distribución persona-por-capacidad; distintas capacidades pueden nombrar personas distintas, pero la gravedad y el número por debajo del umbral no se representan; las capacidades colectivas, los sujetos no humanos, las generaciones futuras y la deliberación pública no se modelan. El mapeo central es una proyección de comparación. La página de investigación registra las fuentes de Nussbaum, Sen, Robeyns y SEP inspeccionadas.

### Rights (Hohfeldian) (derechos) {#rights-hohfeldian}

**Contexto y lectura:** un análisis estructural de respeto de derechos de reclamación sobre los cuatro incidentes de Hohfeld: reclamación, libertad, poder, inmunidad. Una reclamación se correlaciona con un deber dirigido; una libertad con un no-derecho; un poder con una responsabilidad; una inmunidad con una incapacidad. La infracción no es violación: una necesidad, consentimiento o especificación aportados pueden derrotar la violación. Una regla de prioridad selecciona qué derecho prevalece pero no borra una infracción. La autorización legal por sí sola no derrota un derecho moral de reclamación; puede justificar alterar un poder o una inmunidad.

**Premisas:** `rights.right_asserted`, `rights.incident_type`, `rights.directed`, `rights.duty_fulfilled`, `rights.infringed`, `rights.justification`, `rights.conflict`, `rights.priority_rule`, `rights.asserted_right_prevails`, `rights.liberty_interfered`, `rights.claim_right_against_interference`, `rights.power_removed`, `rights.immunity_breached`.

**Regla y veredictos:** sin derecho afirmado, una reclamación no dirigida o una libertad desnuda sin un derecho de reclamación separado `NOT_APPLICABLE` o `RIGHTS_RESPECTED`; una reclamación incoherente `UNDETERMINED`, comprobada antes de la capa de conflicto; un conflicto sin regla de prioridad `RIGHTS_CONFLICT`; una regla de prioridad que selecciona el derecho afirmado mientras sigue infringido `RIGHTS_PRIORITIZED`; una infracción anulada o justificada `RIGHTS_INFRINGED_JUSTIFIED`; una infracción injustificada, incluido un derecho de reclamación apoyado solo por autorización legal, `RIGHTS_VIOLATED`.

**Limitaciones y fuentes:** el motor no decide qué derechos existen ni si un derecho afirmado es moralmente válido; no puede representar derechos de grupo, asignación de derechos positivos, remedios ni los varios incidentes de un derecho molecular en un solo veredicto. `RIGHTS_PRIORITIZED` registra la resolución de prioridad y la infracción restante sin aportar un remedio. El mapeo central es una proyección de comparación. La página de investigación registra las fuentes de Hohfeld, Duarte d'Almeida, Wenar y SEP inspeccionadas.

### Discourse Ethics (Habermas) (ética del discurso) {#discourse-ethics-habermas}

**Contexto y lectura:** una evaluación de una norma, no de un acto puntual. El principio (D) pregunta si todas las personas posiblemente afectadas podrían aceptar como participantes en un discurso racional; el principio (U) pregunta si todas las personas afectadas pueden aceptar las consecuencias y efectos secundarios de la observancia general y preferirlos a las alternativas conocidas. Las reglas del discurso exigen inclusión, igualdad de estatus, libertad de cuestionar y no coerción.

**Premisas:** `discourse_ethics.affects_others`, `discourse_ethics.affected_included`, `discourse_ethics.equal_standing`, `discourse_ethics.freedom_to_question`, `discourse_ethics.coercion_absent`, `discourse_ethics.consequences_considered`, `discourse_ethics.alternatives_considered`, `discourse_ethics.consequences_preferred`, `discourse_ethics.acceptability`, `discourse_ethics.application_contested`.

**Regla y veredictos:** sin otro afectado `NO_NORMATIVE_CLAIM`; una condición del discurso fallida `DISCOURSE_CONDITIONS_UNMET`; aceptabilidad no probada o consecuencias/alternativas no consideradas `JUSTIFICATION_UNDERDETERMINED`; aceptación universal de un compromiso justo entre intereses particulares `JUSTIFICATION_UNDERDETERMINED`; consecuencias no preferidas a una alternativa conocida, o un rechazo recíproco razonado y generalizable, `DISCURSIVELY_UNJUSTIFIED`; un rechazo no generalizable o desnudo `JUSTIFICATION_UNDERDETERMINED`; una norma justificada con aplicación contestada `APPLICATION_UNCERTAIN`; en otro caso `DISCURSIVELY_JUSTIFIED`.

**Limitaciones y fuentes:** el motor no puede ejecutar un discurso, descubrir a las partes afectadas, probar la generalizabilidad de una razón ni comparar resultados por sí mismo; solo informa lo que aporta el evaluador. Una norma popular y legalmente promulgada puede seguir siendo `DISCURSIVELY_UNJUSTIFIED` por una objeción razonada generalizable o un resultado peor que la alternativa. La página de investigación registra *Conciencia moral y acción comunicativa* (1990), el SEP, las conferencias Howison y fuentes relacionadas inspeccionadas.

### Sentimentalism (Humean) (sentimentalismo) {#sentimentalism-humean}

**Contexto y lectura:** el objeto de evaluación es el rasgo de carácter que expresa una acción, no la acción directamente. Los cuatro rasgos de Hume son la agradabilidad inmediata al agente o a otros y la utilidad al agente o a otros, juzgadas desde el punto de vista común corregido. La justicia, la fidelidad y la lealtad son virtudes artificiales aprobadas por la utilidad pública de su observancia general.

**Premisas:** `moral_sentimentalism.agreeable_to_agent`, `moral_sentimentalism.agreeable_to_others`, `moral_sentimentalism.useful_to_agent`, `moral_sentimentalism.useful_to_others`, `moral_sentimentalism.common_point_of_view`, `moral_sentimentalism.artificial_virtue`.

**Regla y veredictos:** una evaluación no corregida `UNDETERMINED`; una virtud artificial útil a otros `APPROVED_AS_ARTIFICIAL`; solo rasgos negativos `DISAPPROVED`; rasgos positivos y negativos `MIXED`; solo rasgos positivos `APPROVED`; todos neutrales `UNDETERMINED`.

**Limitaciones y fuentes:** el motor no puede sentir aprobación; informa lo que un espectador corregido sentiría según los juicios del evaluador. El proxy de cuatro rasgos no captura la paz interior del bribón sensato, y el punto de vista común no es un algoritmo. Smith y Hutcheson son especificaciones rivales, no se mezclan. La página de investigación registra las fuentes de Hume, Smith, Hutcheson y SEP inspeccionadas.

### Environmental (Leopold) (ambiental) {#environmental-leopold}

**Contexto y lectura:** la máxima de Leopold: una cosa es correcta cuando tiende a preservar la integridad, estabilidad y belleza de la comunidad biótica, e incorrecta cuando tiende a lo contrario. El motor implementa la máxima, no toda la ética de la tierra. Los tres bienes no se ordenan. Una tendencia preservadora se califica por el daño individual alto y por un efecto futuro degradante.

**Premisas:** `environmental.biotic_community_affected`, `environmental.integrity_effect`, `environmental.stability_effect`, `environmental.beauty_effect`, `environmental.individual_harm`, `environmental.future_generations_effect`.

**Regla y veredictos:** sin relación con una comunidad biótica `NOT_APPLICABLE`; efecto comunitario incierto `UNDETERMINED`; preservación y degradación juntas `MIXED`; ninguna de las dos `NOT_APPLICABLE`; preservación con daño individual alto o futuro degradante `MIXED`, con efectos individuales o futuros inciertos `UNDETERMINED`, en otro caso `PRESERVES_INTEGRITY`; degradación con futuro preservador `MIXED`, con futuro incierto `UNDETERMINED`, en otro caso `HARMS_INTEGRITY`.

**Limitaciones y fuentes:** el motor no puede agregar contribuciones dispersas en un efecto acumulativo; el alcance de la titularidad y la reversibilidad siguen siendo vocabulario público, pero no premisas vinculadas; el problema de la no identidad, el descuento y la resolución del fascismo ambiental no están resueltos. La página de investigación registra que Leopold se citó mediante fuentes secundarias y enumera lo inspeccionado.

### Epicurean (epicúreo) {#epicurean}

**Contexto y lectura:** hedonismo prudencial terapéutico en la lectura catastemática. El bien es un estado asentado de ataraxia (libertad del alma respecto de la perturbación) y aponia (comodidad corporal), no la maximización del placer cinético. El veredicto es digno de elección para la vida feliz del agente, no un juicio moral impersonal.

**Premisas:** `epicurean.tranquility_effect`, `epicurean.bodily_ease_effect`, `epicurean.prudence`, `epicurean.friendship_effect`, `epicurean.justice`, `epicurean.detection_risk`, `epicurean.desire_type`, `epicurean.fear_basis`.

**Regla y veredictos:** la injusticia con riesgo de detección vivo o un miedo identificado, un deseo vacío, el miedo a la muerte o a los dioses, o la imprudencia producen `UNCHOICEWORTHY`; una injusticia segura sin riesgo de detección ni miedo produce `UNJUST_BUT_SECURE`; exposición a la justicia no resuelta, un deseo mixto o indeterminado, un miedo indeterminado u otro, o una amistad o efecto asentado inciertos producen `UNDETERMINED`; una pérdida asentada en ambas dimensiones, o en una sin ganancia en la otra, `UNCHOICEWORTHY`; un intercambio no ordenado entre las dimensiones `NEUTRAL`; una ganancia en cualquiera de las dimensiones con amistad debilitada `NEUTRAL`, en otro caso `CHOICEWORTHY`; efectos neutrales con amistad debilitada `UNCHOICEWORTHY`, con amistad fortalecida `CHOICEWORTHY`, en otro caso `NEUTRAL`.

**Limitaciones y fuentes:** una injusticia segura se informa como `UNJUST_BUT_SECURE` en lugar de condenarse categóricamente, lo que nombra y no resuelve el problema del bribón sensato; el riesgo de detección y el miedo los aporta el evaluador; otro miedo no identificado no se diagnostica; el motor no modela la práctica terapéutica completa, la comunidad epicúrea, una teoría política de la justicia ni la genealogía del deseo. No decide si la amistad es en última instancia instrumental o intrínseca. La página de investigación registra las fuentes de Diógenes Laercio, Bailey, Lucrecio y SEP inspeccionadas.

## El documento de caso {#the-case-document}

El documento de caso con premisas por clave es la entrada canónica para `run`, `validate`, `new` y `schema`. Solo lleva lo que el llamador evaluó. Su identidad de familia es `format: "objective-morality-case"` y `version: "1"`.

```json
{
  "format": "objective-morality-case",
  "version": "1",
  "label": "library_shift",
  "action": "I promised to cover a friend's library shift. I left to help a classmate study, without arranging cover.",
  "premises": {
    "duty_assessment.duties_upheld": {"value": ["BENEFICENCE"]},
    "duty_assessment.duties_violated": {"value": ["FIDELITY"]},
    "rossian.upheld_degrees": {"value": {"BENEFICENCE": "MODERATE"}},
    "rossian.violated_degrees": {"value": {"FIDELITY": "MODERATE"}}
  }
}
```

La misma historia con la promesa dispensada cambia solo el deber violado y su mapeo de grados:

```json
{
  "format": "objective-morality-case",
  "version": "1",
  "label": "library_shift_released",
  "action": "I promised to cover a friend's library shift. My friend released me from the promise, so I left to help a classmate study.",
  "premises": {
    "duty_assessment.duties_upheld": {"value": ["BENEFICENCE"]},
    "duty_assessment.duties_violated": {"value": []},
    "rossian.upheld_degrees": {"value": {"BENEFICENCE": "MODERATE"}},
    "rossian.violated_degrees": {"value": {}}
  }
}
```

Ejecuta el primero con `morals run case.json --engine rossian` para ver `PRIMA_FACIE_OVERRIDDEN`; ejecuta el segundo para ver `NOT_OVERRIDDEN`. El hecho modificado entra en la premisa, no en la prosa.

### Campos del documento {#document-fields}

| Campo | Obligatorio | Significado |
| --- | --- | --- |
| `format` | sí | Debe ser `"objective-morality-case"`. |
| `version` | sí | Debe ser `"1"`. |
| `label` | sí | Etiqueta de caso no vacía usada en el informe y los mensajes de consistencia. |
| `action` | sí | Texto de acción no vacío pasado a los motores. La mayoría de los motores corregidos no lo leen; identifica el caso y se registra en el informe. |
| `premises` | sí | Objeto que asigna claves de premisa a una entrada cada una. Las claves no declaradas por el perfil seleccionado se rechazan. |
| `profile` | no | Nombre opcional del perfil de caso declarado. La comparación y el lote solo agrupan casos con el mismo perfil declarado y acción. |
| `citations` | no | Objeto que asigna una clave de premisa evaluada a un arreglo de identificadores de fuente. Metadatos registrados; no afecta la evaluación. Una clave de cita debe nombrar una premisa evaluada. |

### Entradas de premisa {#premise-entries}

Cada entrada contiene exactamente uno de:

- `{"value": ...}` — un valor evaluado exacto. Un `0`, `false`, `[]` o `{}` exacto es un valor, no un desconocido.
- `{"constraint": ...}` — un conjunto restringido de valores admisibles. Las formas admitidas son `{"kind": "integer_range", "minimum": ..., "maximum": ...}` y `{"kind": "value_set", "values": [...]}`. Una premisa restringida no es exacta, así que deja al motor indeterminado.
- `{"inapplicable": "reason"}` — la premisa no se aplica. La razón debe ser no vacía. La inaplicabilidad no es `NEUTRAL`.

Una clave ausente es desconocida. El cargador nunca sustituye un valor predeterminado para una premisa faltante.

### Definiciones y el perfil {#definitions-and-the-profile}

Las definiciones provienen del perfil seleccionado. Un documento de caso no puede incrustar una definición ni reemplazar en silencio el significado de una premisa de la que depende otro motor. Una clave que el perfil seleccionado no declara es un error. Si dos casos definen la misma clave de forma incompatible, la comparación y el lote rechazan la comparación en lugar de pretender que las claves significan lo mismo.

`morals schema --document-format case` imprime el esquema draft-07 del perfil canónico. `morals new` escribe una plantilla vacía; `morals new --case NAME` exporta un caso público incluido en forma de claves; `morals new --case NAME` exporta uno de los documentos con claves incluidos. El caso completo exportado convierte las dieciocho hojas clásicas de `MoralContext` en entradas exactas. No inventa las nuevas premisas de los motores corregidos, así que los motores corregidos que necesitan esas premisas quedarán indeterminados en un caso completo exportado. Ese es el resultado verdadero.

El paquete incluye los documentos con claves en `morals/data/cases_v2/`, listados explícitamente por `BUNDLED_DOCUMENT_CASES` y cargados con `load_bundled_document_case`. La reconstrucción `suicide` se cataloga por separado para regresión y nunca es pública:

- `trolley_multitradition` y `trolley_bridge_multitradition` — los casos del desvío y del puente peatonal con premisas para varias tradiciones.
- `trolley_incomplete` — un caso de desvío deliberadamente parcial que deja motores indeterminados.
- `rawlsian_out_of_scope` — las cinco premisas institucionales inaplicables, demostrando que el alcance no es un veredicto `NEUTRAL`.
- `contractualist_coerced_agreement` — la rama no aplicable para un fallo de acuerdo no forzado.
- `rossian_judgment_required` y `rossian_insufficient_information` — un conflicto de deberes sin ordenar y un mapeo de grados faltante.
- Quince reconstrucciones 0.7 en forma de claves (`adultery` a `trolley_switch`), documentadas en [Reconstrucción de casos]({{ '/research/case-reconstruction/' | relative_url }}). Cada una nombra su caso fuente, y la página distingue la reconstrucción de la evidencia original.
- Catorce casos 0.8 basados en fuentes en categorías médica, profesional, ambiental, tecnológica, religiosa, institucional y de privacidad, documentados en [La biblioteca de casos 0.8]({{ '/research/case-library/' | relative_url }}). La biblioteca incluye un par de derechos controlado, un contraejemplo de cuidado, un conflicto genuino, documentos incompletos e inaplicables, y al menos un juicio determinado de cada motor canónico.
- `suicide` es una reconstrucción de regresión no pública. El cargador la acepta para pruebas de regresión, pero queda excluida de `BUNDLED_DOCUMENT_CASES`, `morals cases`, la galería, la página de inicio y toda página pública.

`morals cases` lista por separado el inventario de casos completos y el de documentos con claves. `--case NAME` carga un documento con claves incluido contra el perfil canónico; `--case NAME` carga un caso completo incluido.

El formato JSON de caso completo en `tests/fixtures/legacy_cases/` sigue admitido como entrada de compatibilidad heredada. Un caso completo no tiene `format`/`version`; sus claves son los campos de `MoralContext`. `morals run` lo convierte en una evaluación totalmente exacta y lo evalúa mediante el mismo núcleo. Un caso completo no puede expresar una premisa ausente, así que no puede expresar "desconocido" en el sentido canónico. `morals new --document-format complete` escribe la plantilla heredada.

### El perfil de premisas {#the-premise-profile}

La referencia completa de la capa de contrato es [Contratos de premisas y evaluaciones]({{ '/design/premise-contracts/' | relative_url }}). La tabla generada siguiente proviene del perfil canónico vivo:

{% include generated/premise-inventory.md %}

El perfil actual contiene 175 definiciones de premisa distintas (176 vinculaciones, porque Ley Natural y Jain comparten `shared.less_harmful_alternative_available`). Una definición declara una clave estable, un tipo de valor, una restricción de dominio opcional, un propietario, una versión de semántica y un `semantics_id`. La composición deduplica definiciones compartidas y rechaza una clave cuyo tipo, dominio, versión, propietario o `semantics_id` entre en conflicto.

## El modelo de datos {#the-data-model}

El modelo de datos canónico es el documento de caso con claves descrito arriba: una acción, una etiqueta y un mapeo de claves de premisa a entradas exactas, restringidas o inaplicables. El modelo heredado de caso completo descrito aquí sigue siendo el modelo de datos de los casos completos incluidos, la demostración, la API heredada de Python y los registros históricos de auditoría.

El modelo clásico `MoralContext` combina seis objetos de premisa anidados y una descripción de acción:

| Campo de `MoralContext` | Tipo | Predeterminado |
| --- | --- | --- |
| `universalized_result` | `UniversalizedResult` | todo falso |
| `consequences` | `Consequences` | ceros, horizonte medio, sin impactos |
| `cooperative_outcome` | `CooperativeOutcome` | estable, sin cambio de confianza |
| `trust_impact` | `TrustImpact` | sin violación, sin relaciones, sin impactos |
| `agent` | `Agent` | `STRANGER`, sin virtudes ni vicios |
| `duty_assessment` | `DutyAssessment` | sin deberes respetados ni violados |
| `action_description` | `str` | `"An action was performed."` |

Cada dataclass anidada valida sus campos en `__post_init__` y lanza `TypeError` para un tipo incorrecto. `MoralContext.to_dict()` y `from_dict()` convierten entre el objeto y un diccionario con forma JSON; `context_to_json` / `context_from_json` hacen la E/S de archivos. `MoralContextManager` añade un directorio de datos, `save_context`, `load_context`, `list_contexts` y `context_exists`, con una regla de contención de un solo nombre de archivo. Todas las claves son obligatorias en `from_dict` excepto `Consequences.individual_impact`, que predetermina `{}`. Los nombres de enumeración son cadenas sensibles a mayúsculas.

El modelo de caso completo no es la entrada canónica de evaluación para 0.8. Sus valores predeterminados hacen que una premisa no establecida sea un valor, mientras que el documento con claves hace que una premisa no establecida sea desconocida. Usa el documento con claves cuando esa distinción importe.

## Enumeraciones {#enums}

La entrada heredada de caso completo usa los enums en `morals/philosophy/premises.py`: `AgentType`, `TimeHorizon`, `DutyType`, `RelationshipType`, `ImpactSubject`, `Virtue` y `Vice`. `MoralEnumBase.from_str()` es la frontera JSON: busca un miembro por nombre y lanza `ValueError` si el nombre es desconocido. Los valores de enum en JSON son nombres de miembro y distinguen mayúsculas.

<details>
<summary>Inventario completo de enums heredados (generado)</summary>

{% include generated/enum-inventory.md %}

</details>

`DutyType` está cerrado intencionalmente. Sus siete miembros son los deberes prima facie de W. D. Ross, y la regla Rossian asume exactamente esos deberes. No añadas un miembro sin una regla de grado, pruebas y documentación correspondientes.

Los contratos canónicos de motor también declaran sus propios enums orientados a JSON (por ejemplo `KantianMotive`, `ActionMean`, `ComplaintStanding` y `CentralCapability`). `morals requirements` lista el tipo de valor y el dominio de cada premisa, y `morals schema` imprime el JSON Schema del perfil seleccionado.

### Tipos de veredicto y la proyección central {#verdict-types-and-the-core-projection}

Cada veredicto filosófico se asigna a uno de tres valores centrales: `GOOD`, `BAD` o `NEUTRAL`. La tabla generada siguiente se produce llamando a los métodos `to_core()` y `moral_quality()` de cada veredicto.

Una cadena `quality` resume **la regla implementada**, no una prueba independiente de la afirmación filosófica completa de una tradición. El valor central es una proyección de comparación con pérdida. En particular, un veredicto determinado puede proyectarse a `NEUTRAL` porque el juicio de la tradición no es un permiso deóntico (por ejemplo, un `MIXED_VALUATION` nietzscheano o una acción `RITUALISTIC` confuciana), y `UNDETERMINED` es un estado del ejecutor, no un miembro de la mayoría de los enums de veredicto.

{% include generated/value-table.es.md %}

## Los ocho motores (perfil predeterminado retirado) {#the-eight-engines-retired-default}

Antes de 0.8, el perfil predeterminado era un subconjunto de ocho motores: Kantian, Utilitarian, Aristotelian, Contractualist, Rossian, Nietzschean, Ethics of Care y Rawlsian. Ese perfil separado está retirado. El registro canónico ahora mantiene una implementación por tradición, incluidos los ocho corregidos descritos arriba y los veinte motores de primera pasada. Un `MoralContext` completo todavía se convierte en un caso evaluado totalmente exacto por compatibilidad, pero un motor que lee una premisa fuera del conjunto clásico queda indeterminado con él.

## El ejecutor y los estados de decisión {#the-runner-and-decision-statuses}

`MoralEngineRunner` posee un registro inmutable, un perfil seleccionado y sus propias instancias de motor. La selección predeterminada es todos los motores canónicos en orden de registro.

```python
from morals import AssessedCase, Assessment, MoralEngineRunner

runner = MoralEngineRunner()  # los 28 motores canónicos
runner = MoralEngineRunner(select=["kantian", "rawlsian"])
runner = MoralEngineRunner(select=["Rawlsian"])  # un nombre visible exacto también sirve
runner.select(["ethics_of_care", "kantian"])  # orden del registro, no orden del llamador

case = AssessedCase.from_entries(
	"partial",
	{"kantian.maxim_fails_conception": Assessment.exact(False)},
)
profile = runner.run_case("partial", case)
```

`select` acepta ID estables o nombres visibles exactos, deduplica repeticiones y siempre devuelve los motores seleccionados en orden de registro. Una selección vacía, desconocida o ambigua se rechaza sin cambiar el perfil actual. Un registro personalizado no puede reutilizar un ID canónico ni un nombre visible.

`run_case(action, assessed_case)` es el núcleo único de evaluación. Devuelve un `ProfileResult` con un `EngineDecision` por motor seleccionado. Una decisión es `DETERMINED` con un veredicto, o `UNDETERMINED` con las claves de premisa `missing`, `constrained` o `inapplicable` y ningún valor inventado.

- Un motor está determinado solo cuando cada premisa que lee su contrato es exacta.
- Una premisa ausente es `missing`. Una premisa restringida es `constrained`. Una entrada `inapplicable` es `inapplicable`.
- Ninguna de las tres es un veredicto neutral, y ninguna prueba que las premisas aportadas sean lógicamente insuficientes.
- Las definiciones de un caso deben ser compatibles con cada contrato de motor seleccionado. Una clave coincidente con una versión, tipo, dominio, propietario o semántica distintos lanza `PremiseContractConflict` antes de la evaluación; es un conflicto de contrato, no un veredicto del motor.
- Un motor debe devolver un miembro del tipo de veredicto de su contrato. `None` o el enum de otra tradición lanzan `EngineVerdictError`, no una decisión indeterminada.
- `EngineDecision.judgment_status` dice qué tipo de resultado es el veredicto: `determinate`, `inapplicable`, `insufficient_information`, `conflict` o `undetermined`. No es un segundo veredicto moral. Un motor determinado puede publicar un juicio no determinante, como un `JUDGMENT_REQUIRED` rossiano o un `INQUIRY_INCOMPLETE` pragmatista; el informe lo cuenta por separado y lo excluye de los grupos GOOD/BAD/NEUTRAL.
- `partial_basis=True` marca un veredicto determinado alcanzado desde un subconjunto decisivo mientras premisas no relacionadas siguen sin resolver. `decisive_premises` nombra las premisas aportadas que lo resolvieron; las claves no resueltas se informan como faltantes y nunca se rellenan por defecto.

`ProfileResult.label` es la etiqueta del caso y `ProfileResult.action` es el texto de acción realmente pasado a los motores. El perfil registra las identidades seleccionadas en orden de registro, las definiciones de premisa y el alcance de consistencia.

### Preparación y suficiencia {#readiness-and-sufficiency}

Preparación significa que cada premisa que lee el motor seleccionado es exacta. No significa que la información disponible sea lógicamente suficiente para un veredicto defendible. El informe de suficiencia separado (`morals analyze`, `analyze_sufficiency`, el documento `sufficiency`) examina la suficiencia finita y simbólica. Después de las correcciones 0.8, el conjunto de manifiestos simbólicos auditados está vacío, así que toda solicitud simbólica devuelve `UNSUPPORTED`; la evidencia finita sigue separada. La información faltante no es información neutral.

### Comprobaciones de consistencia {#consistency-checks}

Cada comprobación declara los motores y premisas que necesita. Se ejecuta solo cuando cada motor nombrado está seleccionado y determinado, cada premisa nombrada es exacta y cada definición de premisa es compatible con la definición que la comprobación espera; en otro caso se registra como omitida con `engine_not_selected`, `engine_undetermined`, `premise_not_exact`, `premise_incompatible` o `default_engines_not_selected`. `ProfileResult.consistency_scope` lista qué se ejecutó y por qué no cada comprobación omitida. El informe de consistencia es informativo; una tensión puede ser la parte interesante de un caso.

### Ruta heredada de contexto completo {#legacy-complete-context-path}

`run_engines(action, context)` sigue siendo el adaptador de caso completo. Llama al mismo núcleo mediante una conversión totalmente exacta y devuelve el diccionario de versión 1 indexado por nombre visible. Lanza en lugar de fabricar un veredicto si un motor seleccionado está indeterminado. El documento de resultado completo (`schema_version` `"1"`, sin campo `document`) no cambia para esa ruta. Una ejecución de caso completo sin selección ya no conserva el antiguo perfil predeterminado de ocho motores: el perfil canónico es los veintiocho motores. Un caso completo incluido normalmente determina solo los motores cuyas hojas clásicas bastan; el resto queda indeterminado porque los motores corregidos leen premisas fuera de las dieciocho clásicas.

## Informes {#reports}

`run` produce un `EvaluationReport` autoritativo a partir del `ProfileResult` ejecutado, y cada forma de presentación se deriva de ese informe en lugar de recalcularse desde el ejecutor.

- **Texto** tiene tres niveles de detalle. `standard` es el predeterminado; añade la explicación de ejecución de cada motor, las premisas decisivas y consideradas, las claves no resueltas, las fuentes y las limitaciones. `summary` informa el caso, los resultados, los estados de juicio y la proyección. `verbose` añade cada premisa aportada y su estado de evaluación, los metadatos del motor, el alcance completo de consistencia y los diagnósticos. `full` es un alias aceptado de `verbose`.
- **Markdown** tiene los mismos tres niveles.
- **JSON** es siempre el documento determinista completo `evaluation-report` con `schema_version` `"2"` y `"document": "evaluation-report"`. El detalle solo cambia la presentación; nunca cambia el JSON.

El informe lleva la etiqueta del caso, la acción, las premisas aportadas con su tipo de evaluación y fuente, el perfil seleccionado y las claves de premisa, una entrada por motor, los recuentos resumidos de juicio, los grupos de proyección solo sobre juicios determinantes, las notas de divergencia, el alcance y las notas de consistencia, y la versión del motor con la revisión del código fuente.

```json
{
  "schema_version": "2",
  "document": "evaluation-report",
  "case": {"label": "trolley_switch", "action": "A bystander pulls a railway switch...", "premises": []},
  "profile": {"contract_version": "1", "engine_ids": ["kantian"], "premise_keys": []},
  "summary": {
    "total": 1,
    "determined": 1,
    "undetermined": 0,
    "judgment_counts": {"determinate": 1}
  },
  "engines": [
    {
      "engine_id": "kantian",
      "display_name": "Kantian",
      "contract_version": "2",
      "implementation_id": "morals.philosophy.traditions.kantian:CorrectedKantianEngine",
      "canonical": true,
      "status": "determined",
      "judgment_status": "determinate",
      "partial_basis": false,
      "evaluand": "an action under a maxim",
      "question": "Can the maxim be willed as universal law, and does the action treat humanity as an end?",
      "interpretation_id": "kantian.dual-formulation-practical.v2",
      "maturity": "defensible-with-limitations",
      "premises": ["kantian.maxim_fails_conception"],
      "verdict": {
        "label": "Permissible From Inclination",
        "member": "PERMISSIBLE_FROM_INCLINATION",
        "verdict_type": "KantianMoralVerdict",
        "quality": "Permissible, but the action lacks moral worth because it is done from inclination",
        "judgment_status": "determinate"
      },
      "core_projection": "NEUTRAL",
      "missing": [],
      "constrained": [],
      "inapplicable": [],
      "branch_id": "permitted_from_inclination",
      "decisive_premises": ["kantian.maxim_fails_conception"],
      "considered_premises": ["kantian.humanity_used_merely_as_means"],
      "explanation": "The maxim can be conceived as universal law ...",
      "sources": ["Kant, Groundwork of the Metaphysics of Morals (1785)"],
      "public_sources": ["Kant, Groundwork of the Metaphysics of Morals (1785)"],
      "limitations": ["The case author supplies the maxim facts ..."]
    }
  ],
  "projection": {
    "scale": "GOOD/BAD/NEUTRAL",
    "groups": [{"core": "NEUTRAL", "engines": ["Kantian"]}],
    "caveat": "The GOOD/BAD/NEUTRAL core is a lossy comparison projection..."
  },
  "divergence_notes": ["Only one engine is determined; no cross-engine projection comparison is available."],
  "consistency": {"checks_run": [], "checks_skipped": [], "notes": []},
  "engine": {"version": "0.10.0", "revision": "...", "revision_scope": "builtin_engine_sources_only", "revision_authentication": false, "premise_contract_version": "1"}
}
```

Cada entrada de motor siempre lleva `status`, `judgment_status`, `partial_basis`, el `evaluand`, `question`, `interpretation_id` y `maturity` del contrato, las `premises` leídas, las claves no resueltas `missing`/`constrained`/`inapplicable`, `branch_id`, `decisive_premises`, `considered_premises`, `explanation`, `sources`, `public_sources` y `limitations`. `verdict` y `core_projection` aparecen solo cuando el motor devolvió un veredicto. Un motor que no publica explicación de ejecución tiene `explanation: null` y el informe dice que la razón no se publicó; nunca reconstruye una.

`core_projection` es un dispositivo de comparación con pérdida. Valores centrales iguales no muestran que los motores coincidan, y valores centrales distintos no muestran que un motor esté equivocado. El veredicto autoritativo es el del propio motor. Solo los juicios determinantes entran en los grupos de proyección; los resultados inaplicables, de información insuficiente, de conflicto e indeterminados se cuentan en `judgment_counts` y se listan por separado. Un fallo de ejecución no es un informe en absoluto: el comando sale con error y no se produce ningún informe.

### El documento de resultado de perfil {#the-profile-result-document}

`build_profile_result_document(result)` sigue siendo el documento de máquina versionado para una evaluación seleccionada o parcial. Su familia es `"document": "profile-result"` con `schema_version` `"2"`. Registra la acción, la evaluación efectiva, las definiciones, la preparación, las identidades seleccionadas, cada decisión determinada o indeterminada, el alcance de consistencia y los metadatos de revisión. Una decisión determinada lleva su `judgment_status`, `partial_basis`, `branch_id`, `explanation`, `decisive_premises`, `considered_premises`, `sources` y `limitations`; una decisión indeterminada lleva su `outcome` y `judgment_status`. Está disponible desde la API de Python y lo usan los llamadores que necesitan los campos de la capa de evaluación; la presentación de `run` en la CLI es el informe de evaluación.

### Comparación, barrido y lote con claves {#keyed-comparison-sweep-and-batch}

La API de Python tiene adaptadores con claves (`build_keyed_comparison_document`, `build_keyed_sweep_document`, `build_keyed_batch_document`) con `schema_version` `"4"` y valores `"document"` `"keyed-comparison"`, `"keyed-sweep"` y `"keyed-batch"`. Evalúan mediante `run_case` y preservan el estado determinado o indeterminado y el estado de juicio de cada motor.

- Una comparación con claves informa el documento de caso de cada lado, las definiciones, la preparación, los estados, los veredictos, la consistencia y una diferencia de premisas sobre las entradas con claves. Una fila es `comparable` e informa `value_changed`/`core_changed` solo cuando ambos lados son juicios determinantes; un hallazgo determinado de conflicto o información insuficiente no es un cambio de valor comparable. El resumen informa `non_determinate` por separado. Los dos casos deben compartir un perfil declarado y definiciones compatibles.
- Un barrido con claves varía una premisa exacta de tipo entero, booleano o enum. Cada otra entrada permanece como se evaluó. Un punto registra la evaluación, los estados, los veredictos y la consistencia; una transición registra cambios de estado, incluido un cambio de estado de juicio, e informa un cambio de veredicto solo entre juicios determinantes. Un tramo estable registra su `judgment_status`; `verdict` y `core` son `null` para un tramo no determinante. Las premisas de lista, mapeo y texto se informan como no admitidas en lugar de recibir un dominio inventado.
- Un lote con claves preserva los estados por motor y agrupa los casos por perfil declarado y acción. Las distribuciones de veredicto y núcleo se calculan solo dentro de un grupo y solo sobre juicios determinantes; un hallazgo determinado no determinante se cuenta en `non_determinate`, nunca en las distribuciones GOOD/BAD/NEUTRAL. Las acciones o perfiles no relacionados nunca se agrupan. `partial` significa que algunos motores produjeron un veredicto y otros no.

Los documentos de comparación, barrido y lote de caso completo de versiones 1 y 2 siguen disponibles para sus llamadores existentes. Las formas de versión 2 registran un perfil seleccionado y preservan la semántica heredada del caso completo.

## Formato JSON y familias de documentos {#json-format-and-document-families}

Una entrada de caso completo (heredada) se parece a los archivos de casos incluidos: `action_description` más los seis objetos de premisa anidados, con nombres de miembro de enum como cadenas sensibles a mayúsculas. Un documento de caso con claves es la entrada canónica descrita arriba. La tabla generada siguiente lista los casos públicos curados; el caso `suicide` se incluye para pruebas de regresión pero se excluye deliberadamente de las superficies públicas.

{% include generated/case-inventory.md %}

| Entrada o salida | Identidad | Versión |
| --- | --- | --- |
| Entrada de caso con claves | `format: "objective-morality-case"`, `version: "1"` | `2` |
| Entrada de evaluación | `format: "objective-morality-assessment"`, `version: "1"` | `2` |
| Entrada de caso completo | JSON de `MoralContext`, sin `format`/`version` | esquema de entrada `1` |
| Informe de evaluación | `document: "evaluation-report"`; `schema_version` | `2` |
| Resultado de perfil | `document: "profile-result"`; `schema_version` | `2` |
| Resultado completo | Sin campo `document`; `schema_version` | `2` |
| Comparación | forma; `schema_version` | `1` completo, `2` seleccionado, `4` con claves |
| Barrido | forma; `schema_version` | `1` completo, `2` seleccionado, `4` con claves |
| Lote | forma; `schema_version` | `1` completo, `2` seleccionado, `4` con claves |
| Análisis de suficiencia | `document: "sufficiency"`; `schema_version` | `2` |
| Entrada de dominio/prior/costo del análisis | `format` y `version` en el documento | `2` |
| Registro de auditoría | sin `schema_version` para versión 1; `"2"` completo seleccionado; `"4"` con claves | `1` / `2` / `4` |

Un perfil seleccionado explícito se señala con `profile` en los documentos adaptadores de versión 2 y con el bloque `profile` en el registro de auditoría de versión 2. Un documento con claves se identifica por su `format`/`version`; un documento adaptador con claves por su campo `"document"`. Un consumidor debe rechazar una versión no admitida en lugar de adivinar.

## CLI {#cli}

El comando `morals` es una interfaz de una sola ejecución al mismo motor. El script de consola instalado y `python3 -m morals` se comportan de forma idéntica, y ninguno es interactivo.

```sh
morals --help
morals --version          # 0.10.0
```

Sin argumentos, `morals` imprime su ayuda y sale con 0. No ejecuta la demostración; usa `morals demo` para eso.

| Comando | Qué hace |
| --- | --- |
| `morals demo` | Ejecuta los dos informes de demostración del tranvía con claves a través de 13 tradiciones seleccionadas (texto). |
| `morals run INPUT` | Evalúa un documento de caso con claves, un caso completo o un documento de evaluación mediante los motores seleccionados, o todos los motores canónicos por defecto. `INPUT` es un archivo JSON, `-` para la entrada estándar, `--case NAME` para un caso completo incluido, o `--case NAME` para un documento con claves incluido. |
| `morals analyze INPUT` | Informa determinación finita, relevancia, razones, adquisición, evidencia simbólica, determinación del perfil y uso del presupuesto. Las solicitudes simbólicas devuelven actualmente `UNSUPPORTED` para cada motor canónico. |
| `morals validate INPUT` | Valida un documento de caso con claves, un caso completo o una evaluación, e informa la preparación. |
| `morals new [--case NAME \| --case NAME]` | Escribe una plantilla de caso con claves, exporta un caso completo incluido o exporta un documento con claves incluido. `--document-format complete` escribe la forma heredada del caso completo. |
| `morals compare INPUT INPUT` | Compara dos documentos de caso con claves, casos completos o documentos de evaluación. Los casos completos incluidos pueden nombrarse con `--case`. |
| `morals sweep INPUT` | Varía una premisa escalar exacta en un rango o un conjunto de valores. |
| `morals batch [INPUT ...]` | Evalúa muchos documentos de caso con claves, casos completos o documentos de evaluación e informa agregados descriptivos. |
| `morals schema` | Imprime el JSON Schema de una entrada de caso. `--document-format complete` imprime el esquema heredado del caso completo. |
| `morals replay FILE [--allow-semantic-match]` | Reproduce o reevalúa un registro de auditoría guardado; estricto por defecto. |
| `morals engines` | Lista ID de motor canónicos, nombres, versiones de contrato, recuentos de premisas y valores de veredicto. |
| `morals requirements` | Muestra los requisitos de premisas y las interpretaciones del perfil seleccionado. |
| `morals cases` | Lista los casos incluidos públicos. |

```sh
morals run --case trolley_multitradition --detail verbose
morals run --case trolley_switch
morals run case.json --format json
morals run case.json --engine rawlsian --detail verbose
morals run partial.json --engine rawlsian --format json
morals run partial.json --engine rawlsian --require-determined
morals analyze partial.json --engine rawlsian --reason
morals validate case.json --engine rawlsian
morals requirements --engine rawlsian
cat case.json | morals run - --engine rawlsian --format json
morals new -o my_case.json
morals new --case trolley_switch -o my_case.json
morals new --case trolley_multitradition -o my_case.json
morals compare case.json modified.json
morals sweep case.json --premise kantian.maxim_fails_conception --values false,true
morals batch --bundled
```

`--engine` se puede repetir y acepta ID estables o nombres visibles exactos; `compare`, `sweep` y `batch` también lo aceptan. Sin `--engine`, `run` evalúa todos los motores canónicos. Una decisión indeterminada y un juicio no determinante son resultados válidos y salen con 0; `run --require-determined` escribe igualmente el informe pero sale con 1 cuando algún motor seleccionado está indeterminado o su juicio no es determinante. Una entrada malformada, una familia de documentos o versión no admitida, y un motor desconocido salen con 1.

`compare` acepta documentos de caso con claves, casos completos y documentos de evaluación como entradas de archivo. Informa los estados por motor: una fila compara valores de veredicto solo cuando ambos lados son juicios determinantes, y en otro caso informa la diferencia de estado o de estado de juicio. Un hallazgo determinado de conflicto o información insuficiente no es un valor comparable. Los dos casos deben compartir un perfil de caso declarado y definiciones compatibles. `sweep` exige que la entrada del caso para la clave barrida sea exacta y solo admite premisas enteras, booleanas y de enum; una premisa de lista, mapeo o texto se rechaza en lugar de recibir un dominio inventado. Un cambio de estado cuenta como transición. `batch` acepta documentos con claves, casos completos y documentos de evaluación; agrupa los casos por perfil declarado y acción, y las distribuciones se calculan solo dentro de un grupo y solo sobre juicios determinantes. Un hallazgo determinado no determinante se cuenta en `non_determinate`, nunca en las distribuciones GOOD/BAD/NEUTRAL. Un lote sale con 1 cuando un caso tiene un error de entrada o evaluación o cuando algún motor no está determinado para algún caso; lo indeterminado nunca se cuenta como `NEUTRAL`.

Cada comando que produce salida acepta `-o/--output FILE`; el valor predeterminado es la salida estándar. `run` acepta `-f/--format text|json|markdown` y `--detail summary|standard|verbose` (`full` es un alias de `verbose`). `validate` admite `text` y `json`; `replay`, `engines`, `requirements` y `cases` admiten `text`, `json` y `markdown`. Un archivo de salida que resuelve al propio archivo de entrada del comando se rechaza, igual que una ruta que sobrescribiría un caso del paquete.

### Códigos de salida {#exit-codes}

| Código | Significado |
| --- | --- |
| 0 | Éxito: ayuda, versión, demostración, una evaluación completada (cualquier veredicto), validación, un archivo de caso escrito, esquema, una reproducción coincidente o coincidencia semántica aceptada, motores, requisitos, casos, un análisis válido (incluidos resultados no admitidos, condicionales, incompletos, desconocidos o de contraejemplo), o una parada suave de presupuesto |
| 1 | Error de ejecución: archivo faltante o ilegible, UTF-8 inválido, JSON inválido o demasiado anidado, un número demasiado grande para analizar, caso o documento inválido, entrada de análisis malformada, falta de coincidencia en la reproducción, fallo de escritura de salida, negativa a reemplazar un archivo existente sin `--force`, negativa a sobrescribir un caso del paquete, colisión de entrada/salida, un barrido que no puede construirse, un lote con un caso fallido o indeterminado, una parada dura de presupuesto de análisis, o un `analyze --require-determined` no cumplido |
| 2 | Error de uso: entrada faltante o conflictiva, entradas de comparación mezcladas, dominio de barrido inválido, límite de evaluación excedido, opción desconocida, entradas de análisis conflictivas, dominio más preajuste, desajuste de prior/costo o uso con varios motores, un token de motor vacío, lámina con varios motores, o una sobrescritura de presupuesto inválida |

Un veredicto moral desfavorable no es un fallo. `morals run --case mass_surveillance` sale con 0 aunque los motores devuelvan veredictos desfavorables. Con `--format json`, un error de ejecución se escribe en la salida de error estándar como `{"error": "..."}`, con una lista `"errors"` añadida cuando el caso falló la validación.

`morals cases` lista por separado el inventario curado de casos completos y el inventario de documentos con claves incluidos. El caso `suicide` sigue incluido para regresión pero nunca se lista y no puede cargarse con `--case`; todavía puede ejecutarse desde su archivo. La demostración actual usa los dos documentos del tranvía con claves, no `suicide`.

## Scripts y documentos generados {#scripts-and-generated-docs}

| Script | Qué hace |
| --- | --- |
| `python3 -m scripts.generate_docs` | Regenera los datos, bloques del README, salida de ejemplos, inventarios de enums/valores/casos y el registro de auditoría guardado. `--check` no escribe nada y falla si algo está desactualizado. |
| `python3 -m scripts.generate_research_reports` | Regenera las salidas reales de la CLI incluidas bajo `docs/research/reports/` para cada nivel de presentación y familia de documentos, preservando el front matter de cada página. |
| `python3 -m scripts.build_versioned_docs --staging build/pages --check` | Construye las versiones de documentación raíz, `/dev/` y archivadas, y ejecuta las comprobaciones de localización renderizada y enlaces internos. |
| `python3 -m scripts.generate_comparison` | Actualiza `docs/_data/trolley.json` para la página de inicio. |
| `python3 -m scripts.generate_gallery` | Actualiza `docs/_data/gallery.json` para la galería curada. |
| `python3 -m scripts.check` | Ejecuta ruff, comprobación de formato de ruff, mypy, pytest y `generate_docs --check`. |
| `python3 -m scripts.benchmark` | Mide cargas de trabajo representativas con tiempos medianos y métricas de memoria distintas. |
| `python3 -m scripts.replay_audit <file>` | Reproduce un registro de auditoría de caso completo guardado e informa las comparaciones de veredicto, decisión, perfil, identidad de contrato, versión del paquete, revisión del motor y versión de política. |
| `morals/data/catalog.py` | No es un comando; el módulo contiene las tuplas explícitas `BUNDLED_CASES`, `PUBLIC_CASES` y las tuplas históricas de la galería. |

CI ejecuta pytest y `generate_docs --check` en Python 3.11, 3.12, 3.13, 3.14 y 3.15, con un trabajo experimental 3.16 no bloqueante. El lint es solo local; `scripts.check` es la puerta local.

## Empaquetado y API de Python {#packaging-and-python-api}

Objective Morality 0.10.0 se publicó el 2026-12-13 como una GitHub Release inmutable, en TestPyPI y en PyPI. Añade los ayudantes públicos de creación guiada y el servidor MCP versionado por separado; no cambió ninguna regla filosófica ni veredicto canónico. El paquete requiere Python 3.11 o posterior y no tiene dependencias en tiempo de ejecución; la fórmula de Homebrew instala por defecto el extra opcional de creación interactiva. Las versiones 0.9.1, 0.9.0, 0.8.1, 0.8.0, 0.7.0 y 0.6.0 siguen disponibles, y la fórmula está publicada en el tap público `mthomason/tap`.

El servidor separado `objective-morality-mcp` 0.1.0 se publicó el 2026-12-13 y se describe en la
[guía para agentes]({{ '/es/agents/' | relative_url }}). Su
[listado en el registro MCP](https://registry.modelcontextprotocol.io/v0/servers?search=io.github.mthomason/objective-morality)
está activo con la versión 0.1.0.

```sh
python3 -m pip install objective-morality
python3 -m pip install -e ".[dev]"   # contribuyentes, desde un clon
morals --help     # script de consola, igual que python3 -m morals
```

La API pública es la raíz del paquete `morals`: `from morals import ...`. Exporta los tipos de caso completo (`MoralContext` y sus tipos anidados), los tipos de veredicto heredados, los motores y `MoralEngineRunner`, `MoralContextManager`, la política de barrera y las funciones de reproducción, el esquema y los constructores de resultados de caso completo, y la superficie de contrato/evaluación (`PremiseDefinition`, `EngineContract`, `PremiseBinding`, `ProfileContract`, `AssessedCase`, `Assessment`, `IntegerRange`, `ValueSet`, `EngineDecision`, `ProfileResult`, `PREMISE_DEFINITIONS`, `build_assessment_schema`, `validate_assessment_for`, `build_profile_result_document`).

La superficie 0.8 añade:

- Los alias canónicos predeterminados `DEFAULT_ENGINE_REGISTRY`, `EXPANDED_ENGINE_REGISTRY`, `EXPANDED_ENGINE_IDS`, `EXPANDED_DISPLAY_NAMES` y `expanded_runner()`. El registro canónico en sí es un módulo interno; los consumidores usan los alias de la raíz y `morals engines`.
- `CASE_DOCUMENT_FORMAT`, `CASE_DOCUMENT_VERSION`, `CaseDocumentError`, `LoadedCase`, `load_case_document`, `parse_case_document`, `build_case_document_schema`, `build_case_document_template`, `definitions_from_profile`, `case_document_from_context`, `write_case_document`, `BUNDLED_DOCUMENT_CASES`, `CANONICAL_DOCUMENT_PROFILE` y `load_bundled_document_case`.
- `build_evaluation_report`, `EvaluationReport`, `render_text`, `render_markdown`, `report_document`, `REPORT_SCHEMA_VERSION`, `REPORT_DOCUMENT_KIND`, `REPORT_DETAIL_LEVELS` y `PROJECTION_CAVEAT`.
- Los adaptadores con claves: `build_keyed_comparison_document`, `compare_keyed_assessments`, `build_keyed_sweep_document`, `keyed_sweep_support`, `keyed_sweep_premise_kind`, `build_keyed_batch_document` y las constantes `*_KEYED_SCHEMA_VERSION`; `status_verdicts`, `evaluation_document`, `normalize_keyed_case`, `KeyedCaseInput` y `case_document_from_input`.
- La superficie de auditoría con claves: `KeyedAuditRecord`, `build_keyed_audit_record`, `replay_keyed_audit`, `replay_keyed_audit_file`, `KeyedReplayReport` y `AUDIT_KEYED_SCHEMA_VERSION`.

La superficie 0.10 añade los ayudantes públicos de creación guiada y resolución que usa el servidor MCP local: `start_agent_authoring`, `advance_agent_authoring`, `AUTHORING_PROTOCOL_VERSION`, `AgentAuthoringError`, `STARTER_ENGINE_IDS`, `load_public_document_case`, `document_case_kind` y `parse_premise_constraint`. Son aditivos; ninguna regla filosófica, definición de premisa, veredicto canónico ni esquema de documento existente cambió. En el protocolo guiado, un `skip` solo aplaza una pregunta sin responder; cambiar una respuesta confirmada requiere una revisión explícita o `remove`, y un skip mal dirigido devuelve `skip_conflicts_with_answer`. El servidor MCP, versionado por separado, vive en `integrations/mcp/`. El lanzador de aprovisionamiento local del plugin de Claude Code vive en `integrations/mcp_launcher/`; `scripts/generate_agent_integrations.py` lo empaqueta en el paquete MCP generado, y `scripts/generate_plugin_lock.py` mantiene su bloqueo de dependencias con hashes. Las rutas para agentes se documentan en la [guía para agentes]({{ '/es/agents/' | relative_url }}).

La superficie de suficiencia 0.7 permanece: `analyze_sufficiency`, `build_sufficiency_document`, `SufficiencyAnalysis`, `EngineSufficiency`, los tipos de registro y estado del análisis, los tipos de presupuesto y los modelos explícitos de prior/costo. Estos nombres se resuelven de forma perezosa en el primer acceso para que `import morals` no cargue los adaptadores de cómputo o análisis.

`morals.__version__` es la versión del paquete. Se declara en `morals/_version.py` y `pyproject.toml`; actualiza ambos juntos en el momento de la publicación. `morals/py.typed` marca el paquete como tipado.

En 0.2.0 se eliminaron los métodos de conveniencia `MoralContext.to_json` y `MoralContext.from_json`. En 0.3.0 el script de consola se convirtió en una CLI de una sola ejecución y los casos incluidos se movieron al paquete. En 0.4.0 la CLI ganó `new` y `compare`. En 0.5.0 ganó `sweep` y `batch`. Las versiones 0.6 y 0.7 añadieron las superficies de contrato, evaluación, selección, adaptadores y suficiencia. El trabajo 0.8 reemplaza el perfil predeterminado de ocho motores por el perfil canónico de 28 motores y convierte el documento de caso con claves y el informe de evaluación en la primera ruta.

## Puntos de extensión {#extension-points}

- **Lee la guía de autoría de motores 0.8:** [0.8 engine authoring guide]({{ '/design/0.8-engine-authoring/' | relative_url }}) da la estructura de archivos, las reglas de premisa y veredicto, las pruebas y el registro de investigación para una nueva tradición.
- **Lee las decisiones de integración de la segunda pasada:** [0.8 second-pass integration decisions]({{ '/design/0.8-second-pass/' | relative_url }}) registra el registro canónico, el modelo de caso con claves, el informe, la reproducción histórica y el alcance de proyección del análisis.
- **Migra un llamador 0.7:** [Migrar de 0.7 a 0.8]({{ '/design/0.8-migration/' | relative_url }}) lista el cambio de perfil, la conversión de casos, los niveles de informe, los esquemas de documentos, los cambios intencionales de veredicto y la frontera de reproducción histórica.
- **Comprueba el alcance de interpretación y la madurez:** [madurez del motor y alcance de interpretación]({{ '/maturity/' | relative_url }}) lista el objeto de evaluación, la interpretación declarada, la madurez evidencial y las fuentes públicas de cada motor.
- **Usa la capa de contrato implementada:** [Contratos de premisas y evaluaciones]({{ '/design/premise-contracts/' | relative_url }}) documenta las definiciones, los contratos de motor, las vistas tipadas, los casos evaluados y el documento de resultado de perfil.
- **Inicia el flujo actual:** [Empieza con el perfil canónico]({{ '/es/guides/getting-started/' | relative_url }}).
- **Analiza un caso parcial:** [Analiza un caso]({{ '/es/guides/analyze/' | relative_url }}).
- **Lee el vocabulario del análisis:** [Semántica del análisis]({{ '/research/analysis-semantics/' | relative_url }}).
- **Revisa la aceptación:** el [registro de aceptación y publicación de 0.7.0]({{ '/design/0.7-acceptance/' | relative_url }}) y el [registro de aceptación y publicación de 0.8.0]({{ '/design/0.8-acceptance/' | relative_url }}) cubren las versiones completadas, los resúmenes de artefactos, los flujos de trabajo y la publicación verificada.
- **Añade un caso:** [Agregar un caso]({{ '/es/guides/add-a-case/' | relative_url }}). La ruta canónica es un documento de caso con claves; un caso completo heredado necesita `MoralContext` y una entrada de catálogo si es público.
- **Añade un motor:** [Agregar un marco]({{ '/es/guides/add-a-framework/' | relative_url }}). Define un contrato, una vista de premisas congelada y `evaluate_case`, regístralo en un ejecutor y añade pruebas y una página de investigación. El coordinador integra un registro canónico.
- **Añade un tipo de veredicto:** subclasifica `PhilosophicalMoralValue`, implementa `to_core()` y `moral_quality()`, y decide si el nuevo tipo necesita una nueva comprobación de consistencia o un atributo de detalle de informe.
- **Añade un miembro de enum:** hazlo deliberadamente. `DutyType` está cerrado porque la regla Rossian asume sus siete miembros. Actualiza la referencia, el inventario generado y las pruebas.

## Limitaciones y no objetivos {#limitations-and-non-goals}

- **No es un oráculo moral.** El motor compara modelos explícitos; no descubre una única respuesta correcta.
- **No hay motor de resolución.** Cuando los modelos discrepan, el ejecutor informa el desacuerdo. No decide qué modelo gana y no promedia los veredictos.
- **La proyección de comparación tiene pérdida.** `GOOD`/`BAD`/`NEUTRAL` no agota el veredicto de una tradición. Valores centrales iguales no son acuerdo en el razonamiento; valores centrales distintos no son prueba de que un motor esté equivocado.
- **Tradiciones de primera pasada.** Veinte motores son lecturas declaradas de primera pasada. Sus páginas de investigación exponen qué se inspeccionó, qué está contestado y qué queda sin modelar. Un veredicto determinado es el resultado de la regla implementada, no una afirmación de que la tradición haya quedado exhaustivamente capturada.
- **Juicios aportados por el caso.** Muchos motores dependen de juicios del evaluador como "la máxima falla la concepción", "la acción está en el término medio", "el principio podría rechazarse razonablemente" o "el índice de los menos aventajados es 4". El motor aplica la regla; no verifica esos juicios.
- **Análisis de texto limitado.** Los motores corregidos no analizan la descripción de la acción. El texto de la acción nombra el caso y se registra; las premisas llevan los hechos éticamente relevantes.
- **Proxies y dispositivos gruesos.** Los tres grados de Ross, el índice rawlsiano de bienes primarios, el mapa de estado de capacidades, la escala de cargas contractualista y los enteros utilitaristas son dispositivos de modelado. Nombra el proxy cuando dependas de él.
- **Sin calibración empírica.** Las interpretaciones y escalas gruesas son elecciones, no estimaciones de un estudio.
- **Sin LLM en el bucle.** El motor no llama a un modelo y no conoce hechos fuera del caso.
- **Sin persistencia más allá de JSON.** El motor no mantiene una base de datos. El módulo de barrera escribe un registro de auditoría JSON; el llamador decide dónde almacenarlo.
- **No es asesoramiento legal, médico o de seguridad.** La política de publicación de un proveedor sigue siendo responsabilidad del proveedor.

## Receta del rastro de auditoría: registros históricos y reevaluación {#audit-trail-recipe-historical-records-and-re-evaluation}

Las funciones de barrera construyen tres generaciones de registro de auditoría.

- **Versión 1 (sin versión):** un registro de premisas de `MoralContext` completo y los veredictos del perfil predeterminado retirado. Es anterior a las identidades de contrato y no tiene `schema_version` ni campo `profile`. La reproducción valida estrictamente las premisas registradas, las vuelve a ejecutar bajo el perfil predeterminado actual y compara veredictos, decisión de política, versión del paquete, revisión del código fuente y versión de política. Las identidades de contrato, los metadatos de alcance de revisión y la versión del contrato de premisas no están disponibles para comparar. Un registro histórico cuyas premisas clásicas completas no satisfagan los nuevos contratos de los motores corregidos las reevaluará como indeterminadas, así que no reproducirá sus veredictos registrados. Los registros genuinos de versión 1 conservan su forma y siguen siendo reproducibles como historia; usa los artefactos de la versión que los produjo para reproducir su salida original.
- **Versión 2 (`schema_version: "2"`):** un perfil de caso completo seleccionado. Añade un bloque `profile` con el ID, nombre visible, versión de contrato, ID de implementación, indicador canónico y cobertura de revisión de cada motor. La reproducción selecciona exactamente el perfil registrado. Una implementación personalizada registrada, un motor no registrado o una identidad de implementación discrepante no están admitidos y lanzan en lugar de sustituir código canónico. Un cambio de versión de contrato por sí solo es deriva de metadatos que una coincidencia semántica puede aceptar. La misma limitación de contrato corregido se aplica a un registro histórico de versión 2 cuyos motores seleccionados ahora leen premisas nuevas.
- **Versión 4 (`schema_version: "4"`, `document: "keyed-audit"`):** el registro con claves de 0.8. Almacena el documento de caso con claves completo, las identidades canónicas del perfil seleccionado, el resultado determinado o indeterminado de cada motor con su estado de juicio y ruta de ejecución, las identidades de revisión, el alcance de consistencia y una identidad determinista de explicación. La reproducción analiza el documento almacenado contra el perfil registrado, lo reevalúa mediante `run_case` bajo las implementaciones canónicas registradas e informa los estados y veredictos registrados frente a los reevaluados. Los campos de la entrada de explicación son parte del resultado registrado, así que un cambio de esquema que añada un campo requiere una nueva versión de registro en lugar de una reproducción que no coincida en silencio.

La reproducción de versión 4 distingue el **registro histórico** de su **reevaluación**. `recorded_verdicts` es lo que el registro dice que ocurrió. `reevaluated_verdicts` es lo que las implementaciones registradas actuales producen a partir del caso almacenado. `status_match` y `verdicts_match` los comparan. `semantic_match` exige que coincidan el caso, los estados, los veredictos y el perfil. `strict_match` (también `exact_match`) exige además que coincidan la versión del paquete, la revisión del código fuente del motor, las identidades de contrato, los metadatos de revisión, la versión del contrato de premisas y la identidad de explicación. `rules_changed` es verdadero cuando cambió la revisión, el contrato o la versión del contrato de premisas. Por lo tanto, un cambio de regla nunca produce una coincidencia exacta, aunque los veredictos estables coincidan por casualidad.

La identidad de explicación es un resumen SHA-256 sobre el JSON canónico del documento de caso con claves, el perfil registrado y los resultados registrados por motor. Nombra las entradas a partir de las cuales se construiría una explicación. No es prueba de que exista una explicación y no es una firma de autenticación.

La reproducción es una comprobación de reproducibilidad, no prueba de que un registro nunca se editó: una premisa cambiada puede producir el mismo veredicto, y una edición que preserve cada salida pasaría. Guarda el registro en un almacén de solo adición o firmado si la procedencia importa. `morals replay --allow-semantic-match` acepta resultados coincidentes con deriva de metadatos, imprime una advertencia y sale con 0; el informe sigue exponiendo las diferencias a nivel de campo. Una coincidencia semántica es una declaración sobre veredictos, estados, perfil y política, no una autenticación del registro.

La revisión del motor es un resumen SHA-256 sobre cada módulo que puede cambiar un veredicto: todo `morals/philosophy/` más `morals/adapters/serialization.py`. La política del proveedor, el seguimiento de revisiones y la CLI quedan excluidos. Los registros históricos conservan la revisión que registraron; la reproducción informa una discrepancia en lugar de reescribirlos. Aumenta `POLICY_VERSION` cuando cambie la política de publicación del proveedor. No pongas la hora del reloj dentro del motor; el llamador aporta la marca de tiempo.

## Glosario {#glossary}

- **Documento de caso con claves:** la entrada JSON canónica. Asigna claves de premisa a entradas exactas, restringidas o inaplicables, y una clave ausente significa desconocida.
- **Evaluación (Assessment):** una entrada de premisa. `exact` aporta un valor; `constrained` aporta un conjunto admisible; `inapplicable` aporta una razón por la que la premisa no se aplica.
- **Determinado:** cada premisa que lee el contrato del motor es exacta, así que el motor produjo su veredicto.
- **Juicio determinante:** el veredicto informa una conclusión moral. Un motor determinado puede publicar un juicio no determinante (inaplicable, información insuficiente o conflicto); eso no se cuenta como conclusión moral y se excluye de los grupos de proyección.
- **Indeterminado:** al menos una premisa requerida falta, está restringida o es inaplicable. No es un veredicto ni `NEUTRAL`.
- **Inaplicable:** la premisa no se aplica. Es una razón para una decisión indeterminada, no un valor neutral. Un motor cuya propia pregunta no se aplica puede devolver un veredicto determinado `NOT_APPLICABLE` con estado de juicio `inapplicable`.
- **Conflicto de contrato:** dos definiciones incompatibles reclaman la misma clave de premisa. La evaluación se rechaza en lugar de comparar premisas distintas.
- **Proyección de comparación:** el mapeo con pérdida `GOOD`/`BAD`/`NEUTRAL` de un veredicto específico de la tradición. Es solo para comparar.
- **Perfil de caso declarado:** un nombre de perfil opcional en un caso con claves. La comparación y el lote solo agrupan casos con el mismo perfil declarado y acción.
- **Deber prima facie:** un deber que obliga a menos que entre en conflicto con un deber más fuerte. Los siete deberes de Ross son fidelidad, reparación, gratitud, justicia, beneficencia, automejoramiento y no maleficencia.
- **Universalizabilidad:** la prueba kantiana de si un principio podría ser adoptado por todos sin contradicción.
- **Imperativo categórico:** la prueba kantiana de una máxima que obliga independientemente del deseo.
- **Velo de ignorancia:** el dispositivo de Rawls para elegir principios sin conocer el propio lugar en la sociedad.
- **Eudaimonia:** el florecimiento aristotélico, el fin de la actividad virtuosa.
- **Ética del cuidado:** un enfoque que parte de relaciones, dependencia y necesidades concretas en lugar de reglas abstractas.
- **Convergencia:** distintas tradiciones que alcanzan el mismo veredicto por razones diferentes.
- **Rastro de auditoría:** el registro de entradas, evidencia, veredictos, versiones y decisiones que permite a un revisor reproducir o reevaluar un juicio.
