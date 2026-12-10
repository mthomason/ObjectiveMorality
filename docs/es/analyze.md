---
layout: landing
lang: es-419
locale: es_419
title: "Analizar la suficiencia de un caso"
description: "Pregunta qué veredictos determina un caso parcial, qué premisas aún pueden cambiarlos, qué cubre una prueba y qué significa agotar un presupuesto."
permalink: /es/guides/analyze/
---

# Analizar la suficiencia de un caso

`morals analyze` y `analyze_sufficiency` responden una pregunta más estrecha que un informe de
evaluación:

> Dado lo que se sabe, qué veredictos están determinados sobre este dominio declarado, qué premisas
> aún pueden cambiarlos y qué evidencia respalda cada afirmación.

El informe mantiene separados la evidencia finita, la evidencia simbólica, las familias de razones,
los resultados de adquisición, la determinación de perfil y el agotamiento del presupuesto. No
promedia los veredictos de los motores seleccionados, no clasifica las tradiciones ni produce una
única respuesta moral. Los resultados no admitidos, incompletos, desconocidos y fallidos no son
veredictos.

Para el vocabulario, lee [Semántica del análisis]({{ '/research/analysis-semantics/' | relative_url }})
(inglés). Para empezar con un caso, consulta [Empezar con el perfil canónico]({{ '/es/guides/getting-started/' | relative_url }}).

## Inicio rápido

```sh
morals analyze --document-case trolley_incomplete --engine kantian --reason
morals analyze partial_kantian.json --engine kantian,rawlsian --reason
morals analyze partial_kantian.json --domain domain.json --reason
morals analyze --document-case contractualist_coerced_agreement --engine contractualist --domain domain.json --reason
morals analyze partial_kantian.json --engine rawlsian --prior prior.json --costs costs.json
morals analyze partial_kantian.json --engine rawlsian --require-determined -f json
```

`INPUT` es un caso completo, un documento de caso con claves o un documento de evaluación, como
archivo JSON o `-` para la entrada estándar. `--case NAME` selecciona un caso completo público
incluido; `--document-case NAME` selecciona un documento incluido con claves. `--engine` se puede
repetir o separar con comas y usa por defecto los 28 motores canónicos. Selecciona un motor cuando
quieras un informe enfocado: el perfil predeterminado gasta el presupuesto compartido en todos los
motores.

La salida predeterminada es texto determinista. `-f json` escribe el documento de suficiencia
versionado completo; `-f markdown` escribe una tabla resumen de conclusiones y la misma evidencia en
secciones Markdown. `-o FILE` escribe en un archivo y protege la entrada y los casos empaquetados
contra sobrescritura.

## Leer el informe

Los informes de texto y Markdown comienzan con la misma conclusión derivada de la evidencia y luego
usan estas secciones:

- **Conclusión** — veredictos establecidos, estado de determinación, incertidumbre restante, la
  siguiente pregunta conocida y el resultado de determinación estricta, antes de la evidencia
  detallada.
- **Determinación finita** — el dominio finito declarado, el estado de la exploración, las
  completaciones, los fallos de evaluación, los veredictos atestiguados, la cota superior y la fuerza
  de la afirmación. `supported` significa que el dominio finito se construyó; no es una afirmación de
  que un veredicto moral esté respaldado. Una afirmación finita es exacta solo sobre el dominio
  mostrado.
- **Veredicto y glosa de la regla implementada** — el veredicto del motor, su mapeo central
  `GOOD`/`BAD`/`NEUTRAL` y el texto fijo existente de `moral_quality()`. La glosa describe la regla
  implementada, no una prueba filosófica.
- **Relevancia** — hojas fijas y sin resolver, `RELEVANT`, `IRRELEVANT_PROVEN` o `UNKNOWN`, y el par
  de testigos o el alcance del fallo. La relevancia es paralela a los ejes.
- **Razones** — restricciones establecidas y completaciones compatibles en familias separadas. Una
  completación compatible es hipotética; no es algo que establezca la evaluación.
- **Contraste** — alcanzabilidad del contraste, cubos que excluyen el contraste, razones vacías y la
  advertencia sobre valores múltiples. El razonamiento por contraste requiere un caso completo de
  valores puntuales.
- **Conjuntos permisivos** — solo el dominio finito declarado; la maximalidad se afirma únicamente
  cuando el examen está completo. Se solicitan desde la API de Python; la CLI no tiene una opción de
  conjuntos permisivos.
- **Adquisición** — profundidad y preguntas minimax sin modelo, presentadas como resultado de
  búsqueda y no como determinación moral. El costo esperado y la ganancia de información aparecen solo
  bajo el prior y el modelo de costos nombrados. La probabilidad uno bajo el modelo se mantiene
  distinta de la determinación incondicional sobre completaciones admisibles.
- **Prueba simbólica** — fragmento, dominio efectivo, estado, fuerza de la afirmación, completitud y
  un objetivo o contraejemplo verificado por repetición. `UNSUPPORTED`, `INCOMPLETE` y `UNKNOWN` no
  son veredictos.
- **Determinación del perfil seleccionado** — el dominio finito común, el vector o los vectores
  exitosos, la fuente de evidencia, los testigos conjuntamente exitosos, los componentes de fallo y la
  completitud. No es un consenso ni un veredicto agregado.
- **Presupuesto** — recuentos acumulativos de operaciones, cualquier reserva de terminación y si la
  parada fue suave o dura. Los recuentos de operaciones no son garantías de tiempo ni de memoria.

Un fragmento breve de un informe de texto real (ilustrativo; la salida generada del ejemplo es la
autoritativa):

```text
Moral sufficiency analysis: partial_kantian
Engine version: 0.8.0; revision: <sha256>
Analysis revision: <sha256>
Termination: none

Conclusion
  Kantian: unconditionally determined IMPERMISSIBLE_PERFECT_DUTY (BAD) ...
    Finite evidence: exhaustive scan; 48 completions; no evaluation failures.
    Relevance: every remaining leaf is proven irrelevant over the declared finite domain ...
  Strict determination: met for every selected engine. This is per-engine unconditional
    determination, not selected-profile determination or a consensus.

Engine: Kantian (kantian)

  Finite determination
    Status: supported (finite domain constructed; this is not a claim that a moral verdict is supported)
    Determination: unconditional
    Completions: 48
    Witnessed verdicts (lower bound): IMPERMISSIBLE_PERFECT_DUTY
    Claim strength: exhaustive_declared_domain

  Verdict
    Determined verdict: IMPERMISSIBLE_PERFECT_DUTY (BAD) — Forbidden by a perfect duty ...

Budget
  Caps: max_completions=4000000, ...
  Usage: candidates=..., completions=48, ...
  Budget counts are operation counts, not time or memory guarantees.
```

## Ejecutar el informe de línea de comandos

Este programa ejecuta la CLI real desde un directorio temporal. Lee el informe de texto legible, el
documento JSON versionado, una solicitud de determinación estricta, una prueba simbólica rechazada y
un agotamiento suave del presupuesto. Las dos primeras llamadas declaran un dominio booleano explícito
e informan determinación incondicional. La solicitud estricta tiene éxito sobre la evidencia finita
(sale con 0) mientras registra por separado la prueba simbólica como `unsupported`; tras las
correcciones 0.8, una solicitud simbólica no es una prueba. La llamada de presupuesto establece
`evaluations=0` y devuelve un informe parcial suave.

```python
{% include generated/examples/cli_analyze.py.txt %}
```

```sh
python3 docs/assets/examples/cli_analyze.py
```

{% include generated/cli-analyze-output.md %}

## Leer una evaluación parcial desde Python

Este programa analiza un caso kantiano parcial e imprime la exploración finita y la evidencia de
relevancia. La afirmación finita es exacta solo para el dominio declarado.

```python
{% include generated/examples/analysis_partial.py.txt %}
```

```sh
python3 docs/assets/examples/analysis_partial.py
```

{% include generated/analysis-partial-output.md %}

## Razones establecidas frente a completaciones hipotéticas

Una razón de restricción establecida usa los conjuntos de valores de la propia evaluación. Una
completación compatible elige valores puntuales dentro de una restricción suministrada multivaluada y
se etiqueta como hipotética. Las dos familias nunca se fusionan.

```python
{% include generated/examples/analysis_reasons.py.txt %}
```

```sh
python3 docs/assets/examples/analysis_reasons.py
```

{% include generated/analysis-reasons-output.md %}

## Conjuntos permisivos desde Python

El cálculo de conjuntos permisivos es una capacidad de la API de Python; la CLI no expone una opción
`--permissive`. El resultado registra qué valores de una hoja pueden eliminarse manteniendo el
veredicto objetivo sobre el dominio finito declarado. La maximalidad solo se afirma cuando el examen
se completó.

```python
{% include generated/examples/analysis_permissive.py.txt %}
```

```sh
python3 docs/assets/examples/analysis_permissive.py
```

{% include generated/analysis-permissive-output.md %}

## Adquisición con un modelo explícito

La adquisición minimax no depende de un prior. El costo esperado requiere un `Prior` y un
`CostModel` explícitos; no existe un prior uniforme ni un costo unitario implícitos. El resultado
mantiene separadas la probabilidad del modelo y la determinación incondicional.

```python
{% include generated/examples/analysis_acquisition.py.txt %}
```

```sh
python3 docs/assets/examples/analysis_acquisition.py
```

{% include generated/analysis-acquisition-output.md %}

## Dominios finitos y preajustes de investigación

El análisis nunca inventa una cota para una hoja infinita. Suministra una evaluación exacta, un
conjunto finito de valores restringido o un documento de dominio explícito.

Un documento de dominio es un documento JSON versionado:

```json
{
  "format": "objective-morality-domain",
  "version": "1",
  "values": {
    "rawlsian.least_advantaged_position": [0, 1, 2],
    "rawlsian.best_alternative_least_advantaged_position": [0, 1, 2]
  },
  "note": "reviewed explicit finite declaration"
}
```

Los valores se convierten mediante el enlace real de premisas de cada motor seleccionado. Una hoja
declarada que ningún motor seleccionado enlaza es un error.

`--preset research` selecciona explícitamente un `EXPERIMENTAL_PRESET` etiquetado para uno de los
cinco contratos corregidos cuyos enlaces son finitos: Kantian (96 terminaciones declaradas),
Aristotelian (240), Buddhist (576), Nietzschean (2916) y Rawlsian (72; los tres hallazgos
booleanos de principios más ambos índices de bienes primarios se declaran como `{0, 1, 2}` y los
enteros mayores siguen sin admitirse). El preajuste
sigue el orden actual de enlaces del contrato, informa tamaños por hoja y totales, y nunca se
selecciona automáticamente. Ningún contrato con hojas de texto, lista o mapeo tiene preajuste
registrado; para esos motores suministra un documento `--domain` explícito, o el análisis informa
`UNSUPPORTED`.

## Pruebas simbólicas

La ruta simbólica auditada es deliberadamente estrecha: probaría un objetivo sobre el fragmento
efectivo y las hojas finitas que muestra la prueba, separada de la exploración finita. El fragmento
solo admite comparaciones de orden (`<`, `<=`, `>`, `>=`) entre un entero simbólico y una constante
entera exacta, hojas booleanas o de enumeración finitas y retornos. Se rechazan igualdad, aritmética,
conversiones, formato, evaluación de verdad, iteración, indexación, acceso a atributos y comparación
simbólico-contra-simbólico. Tras las correcciones filosóficas 0.8, **ningún motor canónico tiene un
fragmento simbólico auditado**: solo cuatro contratos canónicos enlazan un entero no acotado, y todos
usan operaciones fuera del fragmento (Rawlsian compara sus dos índices y los formatea con `str()`;
Utilitarian usa `max()` sobre una lista; Mohist usa `== 0`; Capabilities usa `== 0`, itera un mapeo
de capacidades y ese mapeo no tiene dominio de contrato finito). Por eso una solicitud simbólica se
registra como `unsupported` con una razón y un remedio. Un fragmento no admitido nunca se promueve a
veredicto ni a prueba, y un análisis finito no admitido sigue sin admitirse. La maquinaria de
manifiesto se conserva para una futura auditoría deliberada.

```python
{% include generated/examples/analysis_symbolic.py.txt %}
```

```sh
python3 docs/assets/examples/analysis_symbolic.py
```

{% include generated/analysis-symbolic-output.md %}

El ejemplo demuestra la ausencia de un fragmento canónico auditado. No prueba el objetivo, y una
solicitud no admitida nunca se promueve a veredicto ni a prueba. La exploración finita rawlsiana puede
ser `supported` mientras su solicitud simbólica es `unsupported`; las dos rutas de evidencia se
mantienen separadas.

## Perfiles seleccionados

Un perfil examina un dominio finito común e informa un vector de veredictos por motor para una
completación conjuntamente exitosa. Dos vectores conjuntamente exitosos son no determinación, no un
empate que deba promediarse.

```python
{% include generated/examples/analysis_profile.py.txt %}
```

```sh
python3 docs/assets/examples/analysis_profile.py
```

{% include generated/analysis-profile-output.md %}

## Presupuestos y agotamiento

Una llamada de análisis comparte un único libro mayor acumulativo entre la construcción, las
exploraciones, la relevancia, las razones, los conjuntos permisivos, la adquisición, las pruebas
simbólicas y la determinación de perfil. `--budget NAME=VALUE` sobrescribe una reserva para esa
llamada.

```sh
morals analyze partial_kantian.json --engine rawlsian --budget completions=500000
morals analyze partial_kantian.json --engine rawlsian --budget evaluations=0
```

Un agotamiento suave devuelve un informe parcial honesto y sale con 0. Un agotamiento duro escribe el
informe parcial conservado y sale con 1. Una verificación previa de adquisición omitida no consume
nada y no termina el libro mayor; el documento registra los recuentos de estados requeridos y
restantes y declara que la cota es conservadora, no una prueba de que la adquisición sea imposible.

## Determinación estricta

`--require-determined` sale con 1 a menos que todos los motores seleccionados estén determinados
incondicionalmente. Una exploración finita exhaustiva que produce un solo veredicto y ningún fallo lo
satisface. También lo satisface una prueba simbólica completa que establece un objetivo sobre la
evaluación aplicable y la declaración finita solicitada, sin una restricción más estrecha sobre la
afirmación. Una exploración condicional, un fallo, un motor no admitido, un contraejemplo, una prueba
incompleta, una prueba sobre una afirmación más estrecha, o una prueba completa que nombra un objetivo
distinto del de la evidencia finita no lo satisfacen. Una evaluación exacta fuera del dominio finito
declarado o una intersección vacía entre evaluación y declaración tampoco lo satisfacen, aunque la
prueba simbólica esté completa. Un análisis finito no admitido solo porque el dominio aplicable es
ilimitado puede certificarse con una prueba simbólica completa que califique.

El documento se escribe igualmente cuando no se cumple la determinación estricta. La conclusión de
texto y Markdown indica si se cumple, y el documento JSON la registra en `strict_determination`. Esta
opción se refiere a la determinación incondicional por motor; no es lo mismo que el indicador
existente de preparación del perfil seleccionado y no es una afirmación de consenso.

## Códigos de salida y errores

| Código | Significado |
| --- | --- |
| 0 | Un análisis válido. Los resultados no admitidos, condicionales, incompletos, desconocidos o de contraejemplo son resultados válidos. Una parada de presupuesto suave también sale con 0. |
| 1 | Caso o documento de entrada inválido, motor o caso desconocido, archivo de dominio/prior/costo mal formado, fallo de escritura, parada de presupuesto dura, o `--require-determined` incumplido. |
| 2 | Error de uso: entradas en conflicto, `--domain` con `--preset`, desajuste de prior/costo o uso con varios motores, token de motor vacío, contraste con varios motores, o una anulación de presupuesto inválida. |

Con `-f json`, los errores de ejecución van a la salida estándar de error como `{"error": "..."}`. El
documento JSON completo pertenece a la familia versionada de suficiencia: `"document": "sufficiency"`
y `"schema_version": "1"`.

## Alcance

- Las afirmaciones finitas son exactas solo sobre el dominio finito declarado que realmente se
  examinó.
- Las afirmaciones simbólicas se aplican solo al fragmento auditado y al dominio efectivo mostrados.
- Los resultados no admitidos, incompletos, desconocidos y los fallos de evaluación no son
  veredictos.
- Las razones establecidas usan valores suministrados; las completaciones compatibles son
  hipotéticas.
- Un perfil seleccionado no es un consenso, promedio, ranking ni veredicto moral agregado.
- Los presupuestos cuentan operaciones, no tiempo ni memoria.
- Ningún modelo genera texto de explicación.
