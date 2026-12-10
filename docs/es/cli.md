---
layout: landing
lang: es-419
locale: es_419
title: "Usar la línea de comandos"
description: "Evalúa un documento de caso con claves, lee el informe de evaluación, valida entradas, selecciona tradiciones, compara, barre, procesa por lotes y reproduce registros de auditoría."
permalink: /es/guides/cli/
---

# Usar la línea de comandos

El comando `morals` ejecuta el mismo perfil canónico de motores que la biblioteca de Python, un caso a
la vez. El perfil tiene veintiocho motores. Sin `--engine`, se evalúa cada motor canónico;
`--engine` selecciona un subconjunto.

Es determinista y sin conexión. Nunca llama a un modelo, y un veredicto desfavorable es un resultado,
no un error. El motor no promedia los veredictos en una sola respuesta; el valor GOOD/BAD/NEUTRAL que
se muestra para comparar es una proyección con pérdida.

## Ejecútalo

Desde un clon, `python3 -m morals` y el script `morals` instalado se comportan de forma idéntica. Sin
argumentos, el comando imprime su ayuda y sale con 0.

```sh
morals --version
morals --help
```

Los comandos son:

| Comando | Qué hace |
| --- | --- |
| `morals demo` | Ejecuta los dos informes de demostración del tranvía con claves a través de 13 tradiciones seleccionadas (texto). |
| `morals run INPUT` | Evalúa un documento de caso con claves, un caso completo o un documento de evaluación. `INPUT` es un archivo JSON, `-` para la entrada estándar, `--case NAME` para un caso completo incluido, o `--document-case NAME` para un documento con claves incluido. |
| `morals analyze INPUT` | Informa determinación finita, relevancia, razones, adquisición, evidencia simbólica, determinación del perfil y uso del presupuesto. Las solicitudes simbólicas devuelven actualmente `UNSUPPORTED` para cada motor canónico. |
| `morals validate INPUT` | Valida un documento de caso con claves, un caso completo o una evaluación, e informa la preparación. |
| `morals new [--case NAME \| --document-case NAME]` | Escribe una plantilla con claves, exporta un caso completo o documento con claves incluido, o crea un caso con `--interactive`. |
| `morals compare INPUT INPUT` | Compara las premisas y los estados por motor de dos casos. |
| `morals sweep INPUT` | Varía una premisa escalar exacta en un rango o un conjunto de valores. |
| `morals batch [INPUT ...]` | Evalúa muchos casos e informa agregados descriptivos. |
| `morals schema` | Imprime el esquema del documento de caso con claves. `--document-format complete` imprime el esquema heredado del caso completo. |
| `morals replay FILE [--allow-semantic-match]` | Reproduce un registro histórico de caso completo o reevalúa un registro con claves. Estricto por defecto. |
| `morals engines` | Lista los ID de motor canónicos, nombres, versiones de contrato, recuentos de premisas y valores de veredicto. |
| `morals requirements` | Muestra los requisitos de premisas y las interpretaciones del perfil seleccionado. |
| `morals cases` | Lista los inventarios de documentos con claves y de casos completos. |

## Lee el informe de evaluación

`run` construye un `EvaluationReport` a partir del resultado del perfil ejecutado. Cada forma de
presentación deriva de él.

```sh
morals run --document-case trolley_multitradition --detail summary
morals run --document-case trolley_multitradition --detail standard
morals run --document-case trolley_multitradition --detail verbose
morals run --document-case trolley_multitradition --format json
morals run --document-case trolley_multitradition --format markdown --detail verbose
```

El nivel `summary` en texto y Markdown muestra el caso, el perfil, los recuentos de motores
determinados e indeterminados, el veredicto propio y el significado de cada motor determinado, las
premisas no resueltas de cada motor indeterminado, los recuentos de estado de juicio, la proyección
GOOD/BAD/NEUTRAL con pérdida, las notas de divergencia y el alcance de consistencia. `standard` es el
nivel predeterminado; añade la explicación de ejecución de cada motor, las premisas decisivas y
consideradas, las fuentes y las limitaciones. `verbose` añade cada premisa aportada y su estado de
evaluación, los metadatos del motor y el alcance completo de consistencia. `full` es un alias de
`verbose`.

La forma JSON es siempre el documento completo y versionado `evaluation-report`. Identifica el caso,
la acción, las premisas aportadas, el perfil seleccionado, los estados por motor, los estados de
juicio, las rutas de ejecución, los veredictos, los grupos de proyección, las notas de divergencia,
los datos de consistencia y la versión del motor con la revisión del código fuente. El nivel de
detalle solo cambia la presentación; nunca cambia el JSON.

Un motor **indeterminado** no es un veredicto neutral. Significa que al menos una premisa que lee el
motor está ausente, restringida o es inaplicable. El informe indica cuál. `run` sale con 0 para una
evaluación parcial válida. Añade `--require-determined` para una puerta estricta: el informe se
escribe igualmente, pero el comando sale con 1 cuando algún motor seleccionado está indeterminado o
su juicio no es determinante. Por lo tanto, un hallazgo determinado de conflicto o de información
insuficiente también falla la puerta; no basta con que se haya producido un veredicto.

El caso `suicide` sigue formando parte de las pruebas de regresión, pero nunca lo lista
`morals cases` y no puede cargarse con `--case`. La demostración actual usa los dos documentos del
tranvía con claves.

## Documentos de caso y documentos de evaluación

El documento de caso con claves es la entrada canónica. Declara su familia explícitamente:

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

Cada entrada de premisa es exacta (`{"value": ...}`), restringida (`{"constraint": ...}`) o
inaplicable (`{"inapplicable": "reason"}`). La ausencia significa desconocido. Un cero exacto,
`false`, una lista vacía o un mapeo vacío son un valor. Una entrada puede llevar
`"source": "supplied"` o `"source": "converted"`; la fuente se registra y no afecta la evaluación.
Un objeto `citations` puede asignar claves de premisas evaluadas a identificadores de fuente; las
citas son metadatos registrados.

Un caso completo (la forma heredada `MoralContext`) se convierte en una evaluación totalmente exacta.
No puede expresar una premisa ausente. Un documento de evaluación
(`format: "objective-morality-assessment"`) lleva premisas parciales con el mismo vocabulario de
exacta/restringida/inaplicable. El comando detecta la familia del documento por `format` y
`version`; un documento con un campo `premises` pero sin identidad de familia es un error.

`validate` acepta las mismas entradas y separa la validez estructural de la preparación:

```sh
morals validate library_shift.json --engine rossian
morals validate --document-case rawlsian_out_of_scope --engine rawlsian
morals validate --case trolley_switch --engine rossian
```

Un caso parcial estructuralmente válido sale con 0 aunque los motores seleccionados queden
indeterminados. Una entrada inválida sale con 1.

## Selecciona motores

`--engine` selecciona uno o más motores por ID estable o nombre de visualización exacto. Repite la
opción o usa una lista separada por comas:

```sh
morals run --document-case contractualist_coerced_agreement --engine contractualist,rawlsian
morals run library_shift.json --engine rossian
morals run library_shift.json --engine rossian --detail verbose
morals requirements --engine rossian --engine kantian
morals validate library_shift.json --engine rossian --require-determined
```

Una selección se resuelve en el orden canónico del registro. Un token vacío, desconocido o ambiguo es
un error de uso o de ejecución antes de la evaluación. Un motor seleccionado que está indeterminado se
registra con sus claves de premisa no resueltas y nunca se cuenta como `NEUTRAL`.

## Analiza la suficiencia

`morals analyze` informa qué determina un caso parcial sobre un dominio finito explícito o el
fragmento simbólico auditado. Mantiene separados los escaneos finitos, la relevancia, las razones
establecidas, las completaciones hipotéticas, la adquisición, la evidencia simbólica, la determinación
del perfil y el agotamiento del presupuesto. Actualmente ningún motor canónico tiene un fragmento
auditado, así que cada solicitud simbólica devuelve `UNSUPPORTED`. No es un noveno veredicto ni una
respuesta moral agregada.

```sh
morals analyze partial.json --engine kantian --reason
morals analyze partial.json --engine kantian --preset research --reason
morals analyze partial.json --engine rossian --domain domain.json
morals analyze partial.json --engine rossian --prior prior.json --costs costs.json
morals analyze partial.json --engine rossian --require-determined -f json
morals analyze partial.json --engine kantian --budget evaluations=0
```

`--domain FILE` aporta una declaración finita explícita; `--preset research` selecciona
explícitamente los cortes de investigación etiquetados. Son mutuamente excluyentes. `--prior` y
`--costs` deben aportarse juntos y solo con exactamente un motor seleccionado; el costo esperado no
tiene modelo predeterminado. `--reason` calcula las familias de razones; `--foil VERDICT` añade cubos
que excluyen la lámina, implica razones y requiere un motor. `--budget NAME=VALUE` sobrescribe un
fondo de recursos para la llamada.

Un resultado no admitido, condicional, incompleto, desconocido o de contraejemplo es un análisis
válido y sale con 0. Una parada suave de presupuesto escribe un informe parcial honesto y sale con 0;
una parada dura escribe el informe parcial conservado y sale con 1. `--require-determined` sale con 1
a menos que cada motor seleccionado quede determinado incondicionalmente por un escaneo finito o una
prueba simbólica completa que califique; actualmente ningún motor canónico califica para la ruta
simbólica. El documento se escribe igualmente. El formato JSON es el documento de suficiencia
versionado (`"document": "sufficiency"`, `"schema_version": "1"`). El recorrido completo está en
[Analizar un caso]({{ '/es/guides/analyze/' | relative_url }}).

## Descubre los requisitos

`morals requirements` lee los contratos reales de los motores. Muestra las claves de premisa
requeridas por cada motor seleccionado, tipos, dominios, descripciones semánticas, versiones,
identidades de definición e interpretaciones específicas del motor. Las premisas compartidas se
deduplican mediante la composición del perfil.

```sh
morals requirements
morals requirements --engine rossian --engine ethics_of_care
morals requirements --engine rawlsian -f json
```

Un requisito declarado es lo que lee el motor, no una afirmación de que cada premisa declarada sea
lógicamente necesaria para un veredicto. Las premisas usadas solo por comprobaciones de consistencia
opcionales se listan por separado de los requisitos del motor.

## Escribe un caso

`morals new` escribe un documento de caso con claves de forma predeterminada. Sin opciones escribe una
plantilla vacía, que es un punto de partida y no una evaluación de una acción real:

```sh
morals new
morals new -o my_case.json
morals new --document-case trolley_multitradition -o my_case.json
morals new --case trolley_switch -o exported_complete.json
morals new --document-format complete -o legacy_template.json
```

La salida es siempre JSON. `--document-case NAME` exporta un documento con claves incluido;
`--case NAME` exporta un caso completo incluido en forma de claves; `--document-format complete`
escribe la forma heredada del caso completo. `new` protege tu trabajo: sin `--force` se niega a
reemplazar un archivo existente y nunca sobrescribe un caso que se distribuye con el paquete, ni
siquiera en una instalación editable.

## Escribe un caso de forma interactiva

`--interactive` sustituye el modo de exportación por el flujo de creación **Veinte preguntas**. Las
preguntas se generan a partir de los contratos de premisas de los motores elegidos; no se mantiene
un cuestionario aparte:

```sh
morals new --interactive
morals new --interactive -o my_case.json
morals new --interactive --engine kantian --engine rossian --report my_case.report.md
morals new --interactive --resume my_case.json
```

El flujo pregunta por la acción, un nombre de caso y una o más tradiciones. Admite controles
booleanos, enumerados, enteros, de texto, de lista y de mapa con validación inmediata, y ofrece
respuestas de omisión, inaplicable, rango de enteros y conjunto de enumerados cuando el contrato lo
permite. Una pregunta sin responder empieza en «Skip», nunca en una respuesta afirmativa ni en un
valor sustantivo; al corregir se preselecciona la opción guardada, el conjunto restringido, la razón
de inaplicabilidad o el mapa. Cada pregunta ofrece «Back»; el menú final ofrece revisar, corregir y
continuar con un caso incompleto. Una premisa sin responder sigue desconocida y nunca se rellena con
falso, cero o una colección vacía; una lista o un mapa vacío intencional se registra como respuesta
exacta.

Después de cada respuesta se vuelven a evaluar los motores elegidos. Un motor determinado, incluido
uno cuyo juicio parcial fue decisivo, sale del conjunto de preguntas. Cuando todo el contrato de un
motor tiene dominios naturalmente booleanos o enumerados, el análisis existente de adquisición
minimax finita propone su siguiente premisa; en otro caso se usa un orden determinista. El flujo no
afirma conocer el número total de preguntas ni elegir la pregunta globalmente óptima para un perfil
de varios motores.

Las opciones son `--engine NAME` (repetible o separada por comas), `-o/--output FILE`,
`--resume FILE`, `--report FILE`, `--report-format text|markdown|json`,
`--detail summary|standard|verbose`, `--plain` y `--force`. `--interactive` no se puede combinar con
`--case`, `--document-case` ni `--document-format complete`.

El archivo guardado es el documento canónico `objective-morality-case` y funciona con `run`,
`validate`, `compare`, `sweep`, `batch` y `replay`. El perfil declarado registra solo la selección
interactiva de motores. Un caso público incluido puede abrirse con `--resume`, pero es de solo
lectura: al guardar se pide una ruta nueva. El flujo nunca lista ni exporta el caso de regresión no
público `suicide`, y se niega a abrir su archivo empaquetado por ruta.

Los mensajes mejorados necesitan el extra opcional `interactive`. Sin él, o cuando la entrada
estándar no es un terminal, el comando imprime una nota breve y continúa con el menú numerado. El
flujo es totalmente sin conexión y no llama a un modelo. Guardar devuelve 0; salir sin guardar
devuelve 0; una cancelación (Ctrl-C o fin de la entrada) devuelve 130 y guarda un borrador cuando se
conoce la ruta de salida. La [guía de Veinte preguntas]({{ '/es/guides/interactive/' | relative_url }})
es el recorrido completo.

## Compara dos casos

`morals compare` evalúa dos casos e informa las diferencias observadas. Acepta dos rutas de archivo
(con como máximo un `-` para la entrada estándar) o dos nombres de casos completos incluidos.

```sh
morals compare library_shift.json library_shift_released.json --engine rossian
morals compare --case trolley_switch --case trolley_fat_man
morals compare original.json modified.json --format json
```

Las entradas de archivo pueden ser documentos de caso con claves, casos completos o documentos de
evaluación. Los documentos incluidos con claves pueden exportarse primero con
`morals new --document-case NAME -o name.json`. Los dos casos deben compartir un perfil de caso
declarado y definiciones de premisa compatibles. Las etiquetas predeterminadas son el nombre del
archivo, `stdin` o el nombre del caso; `--label` las sobrescribe en orden.

El informe contiene:

- Los documentos de caso, las definiciones, la preparación y una diferencia de premisas sobre las
  entradas con claves.
- Una fila lado a lado por motor con su veredicto determinado y proyección central, o su estado
  indeterminado y las claves no resueltas.
- `value_changed` y `core_changed` solo cuando ambos lados están determinados. En caso contrario, la
  diferencia de estado es la observación.
- Notas de consistencia y metadatos de reproducción.

Los informes nunca nombran una sola premisa como causa de un veredicto cambiado, porque una
comparación puede cambiar varias premisas a la vez. La forma con claves es el esquema versión 4; las
familias anteriores de comparación siguen disponibles para sus llamadores de casos completos.

## Varía una premisa

`morals sweep` mantiene constante cada otra entrada evaluada y varía una premisa exacta en un rango o
un conjunto de valores.

```sh
morals sweep case.json --premise kantian.maxim_fails_conception --values false,true
morals sweep case.json --premise consequences.net_utility --from -20 --to 20 --step 1
morals sweep --document-case contractualist_coerced_agreement --premise contractualist.unforced --values false,true
```

Solo pueden variarse premisas exactas de tipo entero, booleano y enumeración. Una premisa de lista,
mapeo o texto se rechaza en lugar de recibir un dominio finito inventado. Para una premisa entera, da
un rango inclusivo con `--from`, `--to` y `--step`, o una lista explícita con `--values`. Las
premisas booleanas y de enumeración necesitan `--values`; los valores de enumeración son nombres de
miembro (`INCLINATION`, no `inclination`).

Un solo barrido está limitado a 500 evaluaciones de forma predeterminada. `--max` eleva el límite
hasta 5000, y el límite se comprueba antes de ejecutar cualquier evaluación. El informe separa el
veredicto propio de cada motor de su núcleo GOOD/BAD/NEUTRAL, registra cada punto probado e informa
transiciones y tramos estables. Las transiciones son diferencias observadas entre valores probados
consecutivos; un cambio de estado cuenta como transición. Un valor repetido es un punto separado.

**Lee "estable" con cuidado.** La estabilidad se observa solo en los valores probados. Un valor no
probado puede producir un veredicto distinto. Este es el comportamiento de los modelos implementados
bajo premisas controladas, no una probabilidad, un intervalo de confianza ni una afirmación de
certeza filosófica. La forma JSON con claves es el esquema versión 4.

## Evaluación por lotes

`morals batch` evalúa una colección de casos e informa recuentos descriptivos.

```sh
morals batch case1.json case2.json case3.json
morals batch --bundled --format markdown
morals batch --bundled --engine rossian
morals batch --case trolley_switch --case trolley_fat_man
```

Las entradas son archivos posicionales (con como máximo un `-` para la entrada estándar), uno o más
casos completos incluidos `--case NAME`, o `--bundled` para cada caso completo público. `--bundled`
nunca incluye `suicide`. Las entradas de archivo pueden ser documentos de caso con claves, casos
completos o documentos de evaluación.

El lote con claves agrupa los casos por perfil de caso declarado y acción. Nunca agrupa acciones o
perfiles no relacionados. Para cada grupo informa recuentos determinados e indeterminados por motor,
distribuciones de etiquetas de veredicto y distribuciones GOOD/BAD/NEUTRAL. `partial` significa que
algunos motores están determinados y otros indeterminados para un caso. Un caso inválido o ilegible se
registra con sus errores en lugar de abortar la ejecución; el comando sale con 1 si algún caso falló o
algún motor no está determinado, pero escribe igualmente el informe completo. Un fallo del contrato de
veredicto de un motor es un error de implementación y se propaga. La forma JSON con claves es el
esquema versión 4.

La concordancia es un recuento sobre estos casos, no una medida de corrección ni una frecuencia
estadística.

## Reproduce registros de auditoría

Un registro histórico de caso completo y un registro con claves de 0.8 son familias distintas.
`morals replay` lee la versión de esquema del registro y selecciona la ruta correspondiente.

```sh
morals replay report_audit.json
morals replay report_audit.json --allow-semantic-match
```

Para un registro de caso completo de versión 1 o 2, la reproducción vuelve a ejecutar las premisas
registradas bajo el perfil registrado, vuelve a aplicar la política del proveedor e informa
comparaciones campo por campo. La coincidencia estricta es la predeterminada: veredictos, decisión,
perfil, versión de política, versión del paquete, revisión del motor, identidades de contrato de los
motores, metadatos de revisión y versión del contrato de premisas deben coincidir.
`--allow-semantic-match` acepta veredictos, decisión, perfil y política coincidentes con deriva en
los metadatos de paquete, revisión o contrato, imprime una advertencia y sale con 0. Una
implementación personalizada registrada, un motor no registrado o una identidad de implementación
discrepante no están admitidos y nunca se reemplazan con código canónico.

Para un registro con claves de versión 4, la reproducción analiza el documento de caso almacenado
contra el perfil registrado, lo reevalúa mediante `run_case` bajo las implementaciones canónicas
registradas e informa por separado los estados y veredictos registrados y reevaluados. Un cambio de
regla nunca produce una coincidencia exacta, aunque los veredictos estables coincidan por casualidad.
`rules_changed` informa si cambió la revisión, el contrato o la versión del contrato de premisas.

El registro histórico v0.5.0 incluido en `docs/assets/examples/` es una comprobación de migración de
otro tipo. Sus premisas clásicas se reevalúan bajo el perfil actual, donde los motores corregidos
quedan indeterminados porque leen premisas nuevas. Por lo tanto, los veredictos registrados no se
reproducen, y tanto la reproducción estricta como la semántica fallan. El registro sigue siendo
reproducible como historia; usa los artefactos de la versión 0.5.0 para reproducir su salida original.
Una coincidencia semántica, cuando está disponible, es reproducibilidad, no autenticación del registro.

## Para desarrolladores

`run`, `validate` y `analyze` necesitan exactamente una entrada: un archivo JSON, `-` para la entrada
estándar, `--case NAME` o `--document-case NAME`. Una entrada ausente es un error de uso (salida 2);
el comando no esperará en silencio a la entrada estándar.

```sh
morals run case.json
cat case.json | morals run -
morals run --case trolley_switch --format json --output report.json
morals run --document-case trolley_multitradition --format markdown --detail verbose
```

La salida va a la salida estándar de forma predeterminada. `-o/--output FILE` escribe en un archivo y
se niega a sobrescribir la propia entrada del comando o un caso del paquete. En los demás casos, los
comandos de salida truncan y reemplazan un archivo de salida existente sin aviso ni copia de
seguridad. `new` es deliberadamente distinto: crea de forma exclusiva y se niega a un archivo
existente a menos que se dé `--force`.

Los formatos son `text` (predeterminado), `json` y `markdown` para `run`, `analyze`, `replay`,
`engines` y `cases`; `validate` admite `text` y `json`. `run` también acepta
`--detail summary|standard|verbose` (`full` es un alias de `verbose`) para texto y Markdown; JSON es
siempre el documento de máquina completo.

Un veredicto desfavorable o una decisión indeterminada siguen saliendo con 0. Un problema de
ejecución, una entrada malformada o una familia de documentos no admitida salen con 1. Un problema de
uso sale con 2. Con `--format json`, un error de ejecución aparece en la salida de error estándar como
`{"error": "..."}`, de modo que un script puede analizarlo.

## Para agentes de IA

Descubre los casos, lee el esquema, valida y luego ejecuta:

```sh
morals cases --format json
morals engines --format json
morals requirements --engine rossian --format json
morals schema
morals validate --document-case trolley_multitradition --format json
morals run --document-case trolley_multitradition --format json
morals new --document-case trolley_multitradition -o my_case.json
morals compare my_case.json my_case.json --format json
```

`morals schema` imprime JSON Schema draft-07 generado a partir de las definiciones de premisa de los
propios motores. `validate` usa las mismas definiciones que `run`, informa todos los problemas a la vez
y rechaza claves de premisa desconocidas. Eso es más estricto que el deserializador heredado de Python
para casos completos.

El informe JSON es un documento versionado:

```json
{
  "schema_version": "2",
  "document": "evaluation-report",
  "case": {"label": "library_shift", "action": "I promised...", "premises": []},
  "profile": {"contract_version": "1", "engine_ids": ["rossian"], "premise_keys": []},
  "summary": {"total": 1, "determined": 1, "undetermined": 0, "judgment_counts": {"determinate": 1}},
  "engines": [
    {
      "engine_id": "rossian",
      "display_name": "Rossian",
      "status": "determined",
      "judgment_status": "determinate",
      "partial_basis": false,
      "evaluand": "one act's prima facie status",
      "question": "Which prima facie duties does the act honor and violate?",
      "interpretation_id": "rossian.prima-facie-partial-order.v3",
      "maturity": "defensible-with-limitations",
      "premises": ["duty_assessment.duties_upheld"],
      "verdict": {"label": "Prima Facie Overridden", "member": "PRIMA_FACIE_OVERRIDDEN", "verdict_type": "RossianMoralVerdict", "quality": "...", "judgment_status": "determinate"},
      "core_projection": "BAD",
      "missing": [],
      "constrained": [],
      "inapplicable": [],
      "branch_id": "violated_duty_outweighs_upheld",
      "decisive_premises": ["rossian.violated_degrees"],
      "considered_premises": ["duty_assessment.duties_upheld"],
      "explanation": "The strongly violated duty outweighs ...",
      "sources": ["Ross, The Right and the Good (1930; reprint 2002)"],
      "public_sources": ["Ross, The Right and the Good (1930; reprint 2002)"],
      "limitations": ["The case supplies one act's prima facie assessment ..."]
    }
  ],
  "projection": {"scale": "GOOD/BAD/NEUTRAL", "groups": [{"core": "BAD", "engines": ["Rossian"]}], "caveat": "..."},
  "divergence_notes": [],
  "consistency": {"checks_run": [], "checks_skipped": [], "notes": []},
  "engine": {"version": "0.8.1", "revision": "...", "revision_scope": "builtin_engine_sources_only", "revision_authentication": false, "premise_contract_version": "1"}
}
```

Las premisas se repiten tal como las recibieron los motores, y se registran la versión del motor y la
revisión del código fuente, de modo que una ejecución puede reproducirse. El texto `quality` de una
entrada de veredicto explica la regla implementada; no es evidencia independiente de la afirmación
filosófica más amplia de la tradición. El núcleo GOOD/BAD/NEUTRAL es una proyección de comparación con
pérdida, no un consenso ni un promedio.
