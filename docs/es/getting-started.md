---
layout: landing
lang: es-419
locale: es_419
title: "Empezar con el perfil canónico"
description: "Instala el motor, ejecuta un documento de caso con claves por las 28 tradiciones, lee estados determinados e indeterminados y usa los comandos de informe, selección, comparación, barrido, lote y repetición."
permalink: /es/guides/getting-started/
---

# Empezar con el perfil canónico

Este recorrido usa la arquitectura canónica 0.8: documentos de caso con premisas clave, el perfil
de 28 motores, decisiones determinadas e indeterminadas, un informe de evaluación autoritativo y el
informe de suficiencia separado. Un caso aporta solo las premisas que evaluó; una premisa ausente es
desconocida.

**Aviso de versión.** Objective Morality 0.9.1 se publicó el 2026-12-11. El perfil canónico de
28 motores, el documento de caso con claves y el flujo de creación interactiva son el flujo actual.
Instala el paquete publicado con `python3 -m pip install objective-morality`; añade el extra
interactivo opcional con `python3 -m pip install 'objective-morality[interactive]'`. La fórmula de
Homebrew `brew install mthomason/tap/objective-morality` instala el extra interactivo por defecto.
El clon de abajo es para contribuyentes que quieren el árbol de código y las herramientas de
desarrollo. Las versiones 0.9.0, 0.8.1, 0.8.0, 0.7.0 y 0.6.0 siguen disponibles. Objective Morality requiere
Python 3.11 o posterior; el motor y los comandos no interactivos existentes no tienen dependencias
de ejecución.

**Preparación de la versión 0.10.0 (2026-12-13).** El motor 0.10.0 y `objective-morality-mcp` 0.1.0
están preparados para publicación, pero aún no se han publicado. Hasta la publicación, la
instalación 0.9.1 de arriba es la versión actual del índice de paquetes; esta guía y el clon del
árbol describen la superficie preparada de 0.10.0. Después de la publicación, instala
`python3 -m pip install objective-morality==0.10.0`; la instalación separada del servidor está en la
[guía para agentes]({{ '/es/agents/' | relative_url }}).

**¿Prefieres responder preguntas en lugar de editar JSON?** El flujo interactivo formula preguntas
sencillas a partir de los contratos de premisas y guarda un documento de caso con claves normal.
Instala el extra opcional y ejecuta:

```sh
python3 -m pip install 'objective-morality[interactive]'
morals new --interactive
```

La [guía de Veinte preguntas]({{ '/es/guides/interactive/' | relative_url }}) explica los controles,
el comportamiento adaptativo, cómo reanudar y los límites. El resto de esta guía usa los comandos de
una sola ejecución.

```sh
git clone https://github.com/mthomason/ObjectiveMorality.git
cd ObjectiveMorality
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install -e ".[dev]"
# Añade el extra interactivo mientras desarrollas los mensajes:
python3 -m pip install -e ".[dev,interactive]"
```

En Windows, activa el entorno con `.venv\Scripts\activate`. El extra `dev` añade las herramientas de
prueba y documentación; `interactive` añade Questionary para los mensajes mejorados. Salvo que un
paso indique otra cosa, ejecuta todos los comandos desde la raíz del repositorio.

## 1. Descubrir lo disponible

```sh
morals --help
morals engines
morals requirements --engine rossian
```

`morals engines` lista los 28 identificadores canónicos, nombres, versiones de contrato, número de
premisas, identificadores de implementación y valores de veredicto. `morals requirements` lee los
contratos seleccionados, no un catálogo escrito a mano. Un requisito declarado significa "este motor
lee esta premisa"; no es una afirmación de suficiencia lógica.

Los inventarios generados en la [referencia]({{ '/es/reference/' | relative_url }}) muestran cada
motor canónico y cada definición de premisa.

## 2. Ejecutar un caso incluido con claves

El paquete incluye documentos de caso con claves con un único catálogo público de 35 documentos de caso con claves. Empieza con
el caso del tranvía multi-tradición:

```sh
morals run --case trolley_multitradition --detail summary
```

El informe de texto muestra la etiqueta y la acción del caso, el perfil seleccionado, cuántos
motores están determinados e indeterminados, el veredicto y el significado propios de cada motor
determinado, las claves de premisa sin resolver de cada motor indeterminado, la proyección lossy
GOOD/BAD/NEUTRAL, las notas de divergencia y el alcance de consistencia. Añade `--detail verbose` para
ver cada premisa aportada y el contrato, la identidad de implementación, las premisas declaradas y
las claves sin resolver de cada motor:

```sh
morals run --case trolley_multitradition --detail verbose
```

La forma JSON es siempre el documento versionado completo `evaluation-report`:

```sh
morals run --case trolley_multitradition --format json
```

Un motor indeterminado **no** es un veredicto neutral. Significa que al menos una premisa que lee
ese motor está ausente, restringida o es inaplicable. El informe indica cuál. El comando sale con 0
porque un caso parcial válido es un resultado válido. Añade `--require-determined` cuando quien
llama necesita una puerta estricta; el informe se escribe igualmente, pero el comando sale con 1 si
algún motor seleccionado está indeterminado.

## 3. Escribir un caso pequeño con claves

Guarda esto como `library_shift.json`:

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

Valídalo y ejecútalo con el motor Rossian:

```sh
morals validate library_shift.json --engine rossian
morals run library_shift.json --engine rossian --detail verbose
```

La regla rossiana compara deberes prima facie mediante un orden parcial ordinal. La fidelidad es un
deber perfecto; con el mismo grado, prevalece sobre la beneficencia. El veredicto es
**Prima Facie Overridden**. Cambia solo la liberación de la promesa:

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

Guárdalo como `library_shift_released.json` y ejecuta:

```sh
morals run library_shift_released.json --engine rossian
```

Ningún deber listado queda violado, así que el veredicto es **Not Overridden**. El hecho modificado
entró en la premisa, no en la prosa. Esa es la comparación que el motor existe para hacer explícita.

## 4. Observar inaplicabilidad y estado indeterminado

Ejecuta el caso incluido del alcance rawlsiano:

```sh
morals run --case rawlsian_out_of_scope --engine rawlsian
```

Las cinco premisas institucionales se aportan como inaplicables con una razón. El motor Rawlsian
queda indeterminado y el informe lista las claves inaplicables. La inaplicabilidad no es `NEUTRAL`:
el motor no ha dicho que la acción sea moralmente indiferente, solo que la justicia como equidad no
asigna a este objeto un juicio de estructura básica.

Ejecuta el caso incompleto del tranvía con todos los motores:

```sh
morals run --case trolley_multitradition
```

Las premisas que aporta el documento determinan varios motores; el resto quedan indeterminados. Lee
los dos grupos por separado. El informe nunca rellena una premisa ausente con un valor
predeterminado.

## 5. Seleccionar tradiciones

`--engine` se puede repetir o separar con comas:

```sh
morals run --case contractualist_coerced_agreement --engine contractualist,rawlsian
morals run library_shift.json --engine rossian --engine rawlsian
```

Un perfil seleccionado evalúa solo esos motores. El perfil y el informe registran las identidades
seleccionadas en el orden canónico del registro. En el primer ejemplo, el motor contractualista está
determinado y devuelve `NOT_APPLICABLE`; el motor Rawlsian está indeterminado porque el caso no
aporta sus premisas institucionales. Una selección que nombra un motor desconocido falla antes de la
evaluación; un token vacío o ambiguo es un error de uso.

## 6. Leer el informe, no un consenso

La línea GOOD/BAD/NEUTRAL es una **proyección de comparación lossy**. Valores centrales iguales no
muestran que los motores coincidan en el razonamiento, y valores centrales distintos no muestran que
un motor esté equivocado. El veredicto autoritativo es el del propio motor. El informe nunca
promedia los motores, los clasifica ni elige un ganador.

La sección de consistencia informa las comprobaciones ejecutadas y las omitidas, con la razón. Una
comprobación omitida no es una comprobación fallida. La tensión entre motores puede ser la parte
interesante de un caso.

## 7. Crear, validar e inspeccionar el esquema

```sh
morals new -o blank_case.json
morals new --case contractualist_coerced_agreement -o contractualist_case.json
morals new --case trolley_switch -o legacy_case.json
morals schema
morals validate contractualist_case.json
```

`morals new` escribe una plantilla con claves de forma predeterminada. `--case NAME` exporta
un documento incluido con claves; `--case NAME` exporta un caso completo incluido en forma de claves;
`--document-format complete` escribe la forma heredada de caso completo. `morals schema` imprime el
esquema draft-07 del documento de caso con claves; `--document-format complete` imprime el esquema
heredado.

Una entrada con claves es exactamente una de `{"value": ...}` (exacta), `{"constraint": ...}`
(restringida) o `{"inapplicable": "reason"}` (inaplicable). Una clave ausente es desconocida. El
cargador rechaza una clave de premisa que el perfil seleccionado no declara; un caso no puede
incrustar una definición ni redefinir una premisa en silencio.

## 8. Comparar, barrer y procesar por lote

```sh
morals compare library_shift.json library_shift_released.json --engine rossian
morals sweep contractualist_case.json --premise contractualist.unforced --values false,true
morals batch contractualist_case.json --engine contractualist
```

- `compare` evalúa ambos lados bajo el mismo perfil e informa diferencias de premisas y estados por
  motor. Una comparación de veredictos solo se informa cuando ambos lados están determinados; de lo
  contrario, la diferencia de estado es la observación.
- `sweep` varía una premisa exacta de tipo entero, booleano o enumeración y mantiene constante el
  resto del caso evaluado. Un cambio de estado cuenta como transición. Una premisa de lista, mapa o
  texto se rechaza en lugar de recibir un dominio inventado.
- `batch` preserva el estado de cada motor y agrupa los casos por perfil declarado y acción. Nunca
  agrupa acciones no relacionadas y nunca cuenta un motor indeterminado como `NEUTRAL`.

Las formas JSON del perfil seleccionado están versionadas. La CLI sale con 1 cuando un lote tiene un
error o un caso indeterminado, pero escribe igualmente el informe completo.

## 9. Analizar la suficiencia

Estar listo significa que cada premisa que lee el motor seleccionado es exacta. **No** significa que
la información disponible baste lógicamente para un veredicto defendible. El informe de suficiencia
separado toma un documento de evaluación:

```json
{
  "format": "objective-morality-assessment",
  "version": "1",
  "label": "partial_kantian",
  "premises": {
    "kantian.maxim_fails_conception": {"value": false}
  }
}
```

Guárdalo como `partial_kantian.json` y ejecuta:

```sh
morals analyze partial_kantian.json --engine kantian --reason
morals analyze partial_kantian.json --engine kantian --format json
```

El informe de texto muestra el dominio finito realmente examinado, el resultado del escaneo, la
relevancia de las hojas restantes y cualquier familia de razones. Una afirmación finita es exacta
solo para ese dominio declarado. Consulta [Analizar un caso]({{ '/es/guides/analyze/' | relative_url }})
para el recorrido y [Semántica del análisis]({{ '/research/analysis-semantics/' | relative_url }})
(inglés) para el vocabulario.

## 10. Reproducir un registro de auditoría

Un registro histórico de caso completo y un registro 0.8 con claves son familias distintas. La
repetición lee la versión de esquema del registro y elige la ruta correspondiente:

```sh
morals replay docs/assets/examples/report_audit_v0.5.0.json
morals replay docs/assets/examples/report_audit_v0.5.0.json --allow-semantic-match
```

El registro v0.5.0 es un registro histórico genuino, no uno sintetizado con el código actual. Sus
premisas son premisas clásicas completas, y la repetición actual las reevalúa bajo el perfil actual.
Los motores corregidos leen premisas fuera de ese conjunto clásico, así que quedan indeterminados y
los veredictos registrados no se reproducen. Tanto la repetición estricta como la semántica fallan;
el registro sigue siendo reproducible como historia. Para reproducir su salida original, usa los
artefactos de la versión 0.5.0.

Un registro con claves de versión 4 almacena el documento de caso, el perfil seleccionado, el estado
determinado o indeterminado de cada motor y las identidades de revisión. La repetición reevalúa el
caso almacenado bajo las implementaciones canónicas registradas e informa por separado los estados y
veredictos registrados y reevaluados. Un cambio de regla nunca produce una coincidencia exacta,
incluso cuando los veredictos estables coinciden. Una coincidencia semántica es reproducibilidad, no
autenticación del registro.

## 11. Ejecutar los recorridos de Python

Los ejemplos siguientes usan los mismos documentos con claves y contratos canónicos que la CLI. Cada
uno es un programa completo.

### Un recorrido de perfil seleccionado

```python
{% include generated/examples/getting_started.py.txt %}
```

Ejecútalo:

```sh
python3 docs/assets/examples/getting_started.py
```

{% include generated/getting-started-output.md %}

El primer informe evalúa `trolley_incomplete` con Kantian, Ethics of Care y Rawlsian: un veredicto
determinado y dos motores indeterminados. El segundo evalúa `rawlsian_out_of_scope` e imprime las
claves inaplicables. Estar listo no es suficiencia lógica.

### Comparación, barrido y lote con claves

```python
{% include generated/examples/research_adapters.py.txt %}
```

Ejecútalo:

```sh
python3 docs/assets/examples/research_adapters.py
```

{% include generated/research-adapters-output.md %}

Los tres adaptadores evalúan mediante `run_case` y conservan el veredicto determinado o el estado
indeterminado de cada motor. Un lote agrupa solo casos que comparten un perfil declarado y una
acción.

### Repetición de auditoría con claves

```python
{% include generated/examples/audit_replay.py.txt %}
```

Ejecútalo:

```sh
python3 docs/assets/examples/audit_replay.py
```

{% include generated/audit-replay-output.md %}

Un registro con claves recién creado se reproduce exactamente. Editar una premisa mantiene la
comparación de estados pero rompe los veredictos y la coincidencia semántica. La repetición es
reproducibilidad, no autenticación.

### Nombres históricos

La documentación anterior 0.7 usaba claves como `universalized_result.self_collapse` y
`cooperative_outcome.societal_trust_change`, y comandos como
`morals run kantian.json --engine kantian --engine rawlsian`. Esos nombres describían el conjunto
clásico de premisas retirado. Los contratos canónicos usan las claves que muestra
`morals requirements`; los ejemplos anteriores se han migrado al modelo con claves.

## 12. Siguientes pasos

- [La referencia del proyecto]({{ '/es/reference/' | relative_url }}) para cada motor, premisa,
  estado, campo de informe, familia de documentos y comando de la CLI.
- [Contratos de premisas y evaluaciones]({{ '/design/premise-contracts/' | relative_url }}) (inglés)
  para la capa de definición, evaluación y contrato de perfil.
- [Usar la línea de comandos]({{ '/es/guides/cli/' | relative_url }}) para todos los comandos, formatos
  y códigos de salida.
- [Agregar un framework]({{ '/es/guides/add-a-framework/' | relative_url }}) para un motor propio
  tipado.
- [Analizar un caso]({{ '/es/guides/analyze/' | relative_url }}) para informes de suficiencia,
  dominios explícitos, modelos de adquisición, pruebas simbólicas y agotamiento de recursos.
