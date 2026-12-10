---
layout: landing
lang: es-419
locale: es_419
title: "Agregar un caso"
description: "Agrega un caso mínimo con claves, un caso completamente especificado y un caso solo JSON a Objective Morality."
permalink: /es/guides/add-a-case/
---

# Agregar un caso

Un caso es un documento de caso con claves: una acción, una etiqueta y las premisas que evaluaste. Puedes construirlo en Python, escribirlo como JSON o cargar un archivo JSON existente.
Los tres ejemplos siguientes son programas completos; ejecútalos desde la raíz del proyecto o
cópialos junto a `README.md`.

Si eres nuevo en el proyecto, lee primero [Escribe tu primer caso ético]({{ '/es/write-a-case/' | relative_url }}).
Explica el ejemplo del turno de biblioteca y la regla rossiana.

## Ejemplo simple

El caso mínimo útil aporta una acción y las premisas de deberes rossianos. Cada premisa es una
entrada en el mapa `premises`.

```python
{% include generated/examples/add_case_simple.py.txt %}
```

Ejecútalo desde la raíz del proyecto:

```sh
python3 docs/assets/examples/add_case_simple.py
```

Espera:

{% include generated/add-case-simple-output.md %}

El script selecciona solo el motor Rossian (rossiano). El documento aporta exactamente las cuatro
premisas que ese motor lee, así que el informe está determinado. Un documento con claves solo aporta
las premisas evaluadas: una clave ausente es desconocida. Si seleccionas un motor cuyas premisas
requeridas faltan, ese motor queda indeterminado; nunca recibe un valor predeterminado y nunca se
cuenta como `NEUTRAL`.

## Ejemplo completo

El ejemplo completo aporta cada premisa que lee el motor seleccionado. Úsalo como plantilla cuando
un caso necesite más que deberes.

```python
{% include generated/examples/add_case_full.py.txt %}
```

Ejecútalo:

```sh
python3 docs/assets/examples/add_case_full.py
```

Espera:

{% include generated/add-case-full-output.md %}

El programa escribe `my_full_case.json`, lo vuelve a cargar mediante `load_case_document`, evalúa
ambas copias con el mismo ejecutor y compara los dos diccionarios `report_document`.
`Reloaded report matches: True` es la comprobación de reproducibilidad para un caso JSON con claves.

## Qué contiene el documento con claves

| Campo | Qué poner ahí |
| --- | --- |
| `format` | El valor literal `objective-morality-case`. |
| `version` | La versión del documento, actualmente `"1"`. |
| `label` | Un nombre breve para el caso. Aparece en el informe, pero no se analiza como premisa. |
| `action` | Una descripción legible de la acción. El informe la registra; los motores juzgan las premisas. |
| `premises` | Un mapa desde una clave declarada por el perfil seleccionado a exactamente una entrada. |

Cada entrada es exactamente una de estas formas:

| Entrada | Significado |
| --- | --- |
| `{"value": ...}` | Un valor evaluado exacto. Un `0` o `false` exacto es un valor, no una ausencia. |
| `{"constraint": ...}` | Un conjunto de valores restringido, como `IntegerRange` o `ValueSet`. |
| `{"inapplicable": "reason"}` | La premisa no se aplica. Un motor que la requiere queda indeterminado. |

Los ejemplos usan estas claves:

| Clave | La lee | Significado en los ejemplos |
| --- | --- | --- |
| `duty_assessment.duties_upheld` | Rossian | Deberes prima facie que la acción respeta. |
| `duty_assessment.duties_violated` | Rossian | Deberes prima facie que la acción rompe. |
| `rossian.upheld_degrees` | Rossian | Grado ordinal (`SLIGHT`, `MODERATE`, `SERIOUS`) de cada deber respetado. |
| `rossian.violated_degrees` | Rossian | Grado ordinal de cada deber violado. |
| `kantian.maxim_fails_conception` | Kantian | Si la máxima no puede concebirse como ley universal. |
| `kantian.maxim_fails_will` | Kantian | Si la máxima no puede quererse como ley universal. |
| `kantian.omission_fails_conception` | Kantian | La misma prueba para una omisión. |
| `kantian.humanity_used_merely_as_means` | Kantian | Si una persona se usa meramente como medio. |
| `kantian.humanity_end_adopted` | Kantian | Si se adoptan los fines obligatorios de la humanidad. |
| `kantian.motive` | Kantian | `DUTY`, `INCLINATION` o `SELF_INTEREST`. |
| `rawlsian.equal_basic_liberties` | Rawlsian | Si la estructura básica asegura libertades básicas iguales. |
| `rawlsian.fair_value_of_political_liberties` | Rawlsian | Si las libertades políticas iguales tienen su valor equitativo. |
| `rawlsian.fair_equality_of_opportunity` | Rawlsian | Si los cargos están abiertos bajo igualdad justa de oportunidades. |
| `rawlsian.least_advantaged_position` | Rawlsian | El índice de bienes primarios del grupo menos aventajado. |
| `rawlsian.best_alternative_least_advantaged_position` | Rawlsian | El índice de ese grupo en la mejor alternativa factible. |

Ejecuta `morals requirements --engine NAME` para ver las claves declaradas y sus interpretaciones, y
`morals schema` para el esquema draft-07 completo. La
[referencia del proyecto]({{ '/es/reference/' | relative_url }}) lista cada motor canónico y cada
premisa.

## Ruta solo JSON

Si tu caso proviene de otro programa, escribe JSON en lugar de construirlo en Python. El programa
completo siguiente escribe un documento con claves con la biblioteca estándar, lo carga mediante el
cargador público de documentos de caso y lo evalúa con el motor Rawlsian (rawlsiano):

```python
{% include generated/examples/add_case_json.py.txt %}
```

Ejecútalo:

```sh
python3 docs/assets/examples/add_case_json.py
```

Espera:

{% include generated/add-case-json-output.md %}

El programa escribe `my_case.json` en el directorio de trabajo y luego lo carga con
`load_case_document`. El documento aporta las cinco premisas institucionales rawlsianas; el
informe está determinado. Reglas de JSON:

- Un documento con claves necesita `format`, `version`, `label`, `action` y `premises`.
- Una premisa es opcional. Una premisa ausente es desconocida; el cargador nunca la rellena con un
  valor predeterminado.
- Cada premisa presente es exactamente una de `value`, `constraint` o `inapplicable`.
- El cargador rechaza una clave de premisa que el perfil seleccionado no declara. Un caso no puede
  incrustar una definición ni redefinir una premisa en silencio.
- Los nombres de enumeración distinguen mayúsculas y minúsculas: `"FIDELITY"`, `"DUTY"`,
  `"MODERATE"`.
- Usa `morals new -o my_case.json` para una plantilla, `morals schema` para el esquema y
  `morals requirements --engine NAME` para las claves que lee un motor.

### JSON de caso completo heredado

La forma antigua de caso completo todavía se acepta por compatibilidad. El archivo
`full_case.json` incluido es un ejemplo:

```json
{% include generated/examples/full_case.json.txt %}
```

Un caso completo aporta un valor o un predeterminado para cada premisa clásica, así que no puede
expresar una premisa desconocida. Los motores corregidos que leen una premisa fuera del conjunto
clásico quedan indeterminados en ella. Para la ruta canónica, usa el documento con claves de arriba;
`python3 -m morals new --document-format complete -o old_style.json` escribe la forma heredada
cuando la necesites.

## Agrégalo al paquete

La demostración en `morals/cli/demo.py` carga explícitamente dos documentos incluidos con claves.
Para agregar tu caso al paquete:

1. Coloca el documento JSON con claves en `morals/data/cases_v2/`.
2. Agrega su nombre a `BUNDLED_DOCUMENT_CASES` en `morals/data/document_cases.py`. El cargador
   comprueba ese catálogo y nunca recorre el directorio con un comodín.
3. Cárgalo con `load_bundled_document_case("your_case")`, evalúalo con un `MoralEngineRunner` y
   construye un informe de evaluación.
4. Agrega una prueba que ejecute el caso y fije el estado y el veredicto de cada motor seleccionado.
5. Ejecuta `python3 -m scripts.generate_docs` y `python3 -m scripts.check`.

El catálogo es deliberado. El caso `suicide` sigue incluido para regresión, pero no es público y no
se puede cargar por nombre con `--case` ni con `--document-case`.

## Lista de verificación

- [ ] El documento se analiza y, si lo guardas, se vuelve a cargar con `load_case_document`.
- [ ] Cada hecho que cambió aparece como una premisa con clave, no solo en `action`.
- [ ] Las premisas ausentes se dejan ausentes; tu argumento no depende de un predeterminado oculto.
- [ ] El estado y el veredicto de cada motor seleccionado están fijados por una prueba.
- [ ] Si el caso se incluye en el paquete, `BUNDLED_DOCUMENT_CASES` y los inventarios generados se
  actualizan.
- [ ] La discusión nombra la revisión del motor o el commit que ejecutaste.

## Páginas relacionadas

- [Escribe tu primer caso ético]({{ '/es/write-a-case/' | relative_url }}) — la ruta para principiantes.
- [Agregar un framework]({{ '/es/guides/add-a-framework/' | relative_url }}) — agrega un motor nuevo.
- [Referencia del proyecto]({{ '/es/reference/' | relative_url }}) — cada premisa, contrato y regla.
- [Integra el motor]({{ '/es/guides/ai-guardrail/' | relative_url }}) — usa un caso en un rastro de
  auditoría.
