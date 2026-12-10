---
layout: landing
lang: es-419
locale: es_419
title: "Usar la línea de comandos"
description: "Evalúa un caso, valida entradas y lee un resultado legible por máquina sin escribir Python."
permalink: /es/guides/cli/
---

> **Aviso de versión (0.8.0).** Esta página es una traducción de la documentación 0.7, que
> describía ocho motores. La versión 0.8.0 preparada usa un perfil canónico de 28 motores y el
> documento de caso con premisas por clave. Consulta la [página equivalente en inglés]({{ '/guides/cli/' | relative_url }})
> para la referencia autoritativa de 0.8.0 hasta que esta traducción se actualice.


# Usar la línea de comandos

El comando `morals` ejecuta los mismos ocho motores que la biblioteca de Python, un caso a la vez. Para el recorrido 0.6, empieza con [Empezar con la versión 0.6]({{ '/es/guides/getting-started/' | relative_url }}). Está pensado para tres lectores: un estudiante de filosofía que quiere un veredicto sin escribir código, un desarrollador que quiere un resultado JSON estable y un agente de IA que necesita descubrir el formato de entrada y comprobar su propio trabajo.

Es determinista y sin conexión. Nunca llama a un modelo, y un veredicto desfavorable es un resultado, no un error.

## Ejecútalo

Desde una copia del repositorio, `python -m morals` y el script `morals` instalado se comportan igual. Sin argumentos, el comando imprime su ayuda y sale con 0.

```sh
morals --version
morals --help
```

Los comandos son:

| Comando | Qué hace |
| --- | --- |
| `morals demo` | Ejecuta los nueve casos de demostración originales (texto). |
| `morals run INPUT` | Evalúa un caso completo o un documento de evaluación. `INPUT` es un archivo JSON, `-` para la entrada estándar, o `--case NAME`. |
| `morals analyze INPUT` | Informa la determinación finita, la relevancia, las razones, la adquisición, las pruebas simbólicas, la determinación del perfil y el uso del presupuesto. |
| `morals validate INPUT` | Valida un caso completo o una evaluación e informa la preparación. |
| `morals new [--case NAME]` | Escribe una plantilla de caso válida y editable, o exporta un caso público incluido. |
| `morals compare INPUT INPUT` | Compara las premisas y los veredictos seleccionados de dos casos. |
| `morals sweep INPUT` | Varía una premisa escalar en un rango o un conjunto de valores. |
| `morals batch [INPUT ...]` | Evalúa muchos casos e informa agregados descriptivos. |
| `morals schema` | Imprime el JSON Schema para una entrada de caso. |
| `morals replay FILE [--allow-semantic-match]` | Reproduce un registro guardado; estricto por defecto, con opción semántica explícita. |
| `morals engines` | Lista los ocho motores y sus valores de veredicto. |
| `morals cases` | Lista los casos públicos incluidos. |

## Para estudiantes

Empieza listando los casos incluidos y leyendo de qué trata cada uno:

```sh
morals cases
```

Elige uno y evalúalo:

```sh
morals run --case trolley_switch
```

La salida de texto muestra las premisas, los ocho veredictos agrupados en bueno, malo y neutral, una explicación por motor y cualquier tensión entre motores. La demostración original de nueve casos sigue disponible:

```sh
morals demo
```

El caso `suicide` forma parte de la demostración y de las pruebas de regresión, pero nunca aparece en `morals cases` y no se puede cargar con `--case`.

## Analizar la suficiencia

`morals analyze` informa qué determina un caso parcial sobre un dominio finito explícito o el fragmento
simbólico auditado. Mantiene separados el escaneo finito, la relevancia, las razones establecidas, las
completaciones hipotéticas, la adquisición, las pruebas simbólicas, la determinación del perfil y el
agotamiento del presupuesto. No es un noveno veredicto ni una respuesta moral agregada.

```sh
morals analyze partial.json --engine kantian --reason
morals analyze partial.json --engine rawlsian --preset research --reason
morals analyze partial.json --engine rawlsian --domain domain.json
morals analyze partial.json --engine rawlsian --prior prior.json --costs costs.json
morals analyze partial.json --engine rawlsian --require-determined -f json
morals analyze partial.json --engine kantian --budget evaluations=0
```

`INPUT` es un caso completo o un documento de evaluación, un archivo JSON, o `-` para la entrada
estándar. `--domain FILE` aporta una declaración finita explícita; `--preset research` selecciona
explícitamente los cortes de investigación etiquetados. Son mutuamente excluyentes. `--prior` y
`--costs` deben darse juntos y solo con exactamente un motor seleccionado; el costo esperado no tiene
modelo predeterminado. `--reason` calcula las familias de razones; `--foil VERDICT` nombra el
veredicto que se excluye (no un objetivo), añade cubos que excluyen el contraste, implica razones y
requiere un solo motor; `morals engines` lista los valores de veredicto. `--budget NAME=VALUE`
sobrescribe una reserva de recursos para la llamada.

Un resultado no admitido, condicional, incompleto, desconocido o de contraejemplo es un análisis válido
y sale con 0. Una parada suave del presupuesto escribe un informe parcial honesto y sale con 0; una
parada dura escribe el informe parcial conservado y sale con 1. `--require-determined` sale con 1 a
menos que cada motor seleccionado esté determinado incondicionalmente por un escaneo finito o una
prueba simbólica completa que califique; una evaluación exacta fuera del dominio declarado o una
intersección vacía entre evaluación y declaración no califican. El documento se escribe igualmente. El formato JSON es el
documento de suficiencia versionado (`"document": "sufficiency"`, `"schema_version": "1"`). El texto y
Markdown presentan la misma evidencia con secciones separadas y advertencias de alcance. Ambos
comienzan con una conclusión derivada de la evidencia, y el documento JSON registra la determinación
estricta en `strict_determination`.

El recorrido completo está en [Analizar un caso]({{ '/es/guides/analyze/' | relative_url }}) y el
vocabulario en [Semántica del análisis]({{ '/research/analysis-semantics/' | relative_url }}) (inglés).

## Escribe un caso

`morals new` escribe un documento de caso completo, válido y editable. Sin opciones escribe los valores predeterminados del modelo, que son un punto de partida y no una evaluación de una acción real:

```sh
morals new
morals new -o my_case.json
morals new --case trolley_switch -o my_case.json
```

La salida siempre es JSON. `--case NAME` exporta uno de los casos públicos incluidos para que puedas cambiar una sola premisa. Cuando el archivo existe, valídalo y evalúalo con los comandos habituales:

```sh
morals validate my_case.json
morals run my_case.json
```

`new` protege tu trabajo. Sin `--force` se niega a reemplazar un archivo existente (crea el archivo de forma exclusiva, así que no hay una carrera entre comprobar y escribir) y nunca sobrescribe un caso que se distribuye con el paquete, ni siquiera en una instalación editable.

## Compara dos casos

`morals compare` evalúa dos casos e informa las diferencias observadas. Acepta exactamente una de dos formas.

```sh
morals compare original.json modified.json
morals compare --case trolley_switch --case trolley_fat_man
morals compare original.json modified.json -f markdown -o comparison.md
```

Las dos entradas son dos rutas de archivo (como máximo una `-` para la entrada estándar) o dos nombres `--case`. Mezclar un archivo y un nombre incluido es un error de uso, así que los lados izquierdo y derecho nunca son ambiguos. Exporta primero un caso incluido con `morals new --case NAME -o name.json` si quieres compararlo con tu propio archivo. Las etiquetas predeterminadas son el nombre del archivo, `stdin` o el nombre del caso; `--label` las anula en orden.

El informe contiene:

- Las premisas efectivas de ambos casos y una lista estructurada de las premisas que difieren, incluidos campos anidados como `consequences.individual_impact.AGENT`.
- Una tabla lado a lado de los ocho veredictos, cada uno con su valor central GOOD/BAD/NEUTRAL.
- Si cada veredicto cambió y, por separado, si cambió su clasificación central. Una tradición puede cambiar su veredicto y mantener el mismo valor central (por ejemplo, Nietzschean Master Good a Slave Good, ambos buenos).
- Notas de consistencia entre motores para cada caso, y la versión del motor y la revisión del código fuente necesarias para reproducir ambas evaluaciones.

Las listas se comparan como secuencias ordenadas con multiplicidad. Es deliberado: las reglas rossianas y nietzscheanas cuentan entradas, y Ethics of Care suma pesos de relación en punto flotante en el orden de la lista antes de truncar el total, así que reordenar entradas idénticas puede cambiar un veredicto.

Con `--engine`, ambos lados se evalúan bajo el mismo perfil seleccionado y el `schema_version` del JSON pasa a `"2"`, registrando los contratos seleccionados y el alcance de consistencia de cada lado. Sin esa opción, la forma de la versión 1 no cambia.

La comparación informa diferencias observadas, no causas. Cuando cambian varias premisas a la vez, no identifica ninguna de ellas como la causa de un veredicto cambiado.

## Varía una premisa

`morals sweep` mantiene todas las premisas constantes salvo una y evalúa un caso en un rango o un conjunto de valores. Informa cada veredicto, dónde cambia un veredicto y dónde se mantiene estable.

```sh
morals sweep --case trolley_switch --premise consequences.net_utility --from -20 --to 20 --step 1
morals sweep --case trolley_switch --premise cooperative_outcome.stable --values false,true
morals sweep --case trolley_switch --premise agent.agent_type --values STRANGER,FRIEND,FAMILY_MEMBER
```

`--premise` es una ruta con puntos a una sola premisa escalar. Solo se pueden variar enteros, booleanos y enumeraciones; las premisas de lista y de diccionario se rechazan porque variarlas es un experimento combinatorio. Para una premisa entera, da un rango inclusivo con `--from`, `--to` y `--step`, o una lista explícita con `--values`. Las premisas booleanas y de enumeración necesitan `--values`. Los valores de enumeración son los nombres de miembro en mayúsculas (`SHORT`, no `short`). Los valores discretos conservan su orden y multiplicidad: un valor repetido es un punto independiente, y las transiciones se informan por índice de punto.

Un solo barrido está limitado a 500 evaluaciones por defecto. `--max` eleva el límite hasta 5000, y el límite se comprueba antes de ejecutar ninguna evaluación.

El informe separa el veredicto propio de cada tradición de su valor central GOOD/BAD/NEUTRAL, igual que `compare`. Una transición puede cambiar el veredicto y mantener el mismo valor central. El informe también enumera una racha estable para cada motor: los valores probados consecutivos durante los cuales su veredicto no cambió.

**Lee «estable» con cuidado.** La estabilidad se observa solo en los valores probados. Un valor no probado puede producir un veredicto distinto. Son el comportamiento de los modelos implementados bajo premisas controladas, no una probabilidad, un intervalo de confianza ni una afirmación de certeza filosófica.

El documento JSON tiene su propia versión (`schema_version` `"1"`) y registra el caso base, el dominio probado, cada punto evaluado con sus premisas efectivas, las transiciones, las rachas estables, y la versión y revisión del código fuente del motor. Con `--engine` usa `schema_version` `"2"` y añade el perfil seleccionado y un alcance de consistencia; la premisa barrida explícita siempre se evalúa.

## Evaluación por lotes

`morals batch` evalúa una colección de casos e informa recuentos descriptivos.

```sh
morals batch case1.json case2.json case3.json
morals batch cases/*.json --format json
morals batch --bundled --format markdown
morals batch --case trolley_switch --case trolley_fat_man
```

Las entradas son archivos posicionales (como máximo un `-` para la entrada estándar), uno o más casos públicos `--case NAME`, o `--bundled` para todos los casos públicos. `--bundled` nunca incluye `suicide`. El informe conserva el orden de entrada, y cada caso lleva un `index` y su `source`, así que dos entradas con el mismo nombre de archivo siguen siendo distintas.

El informe enumera cada caso con su estado. Un caso inválido o ilegible se registra con sus errores en lugar de abortar la ejecución; el comando sale con 1 si algún caso falló, pero aun así escribe el informe completo en la salida estándar. Los fallos de entrada y los fallos de evaluación se distinguen: un caso que valida pero falla numéricamente durante la evaluación también conserva sus premisas efectivas, así que el fallo se puede reproducir e investigar. Los agregados cubren solo los casos evaluados:

- La distribución de las etiquetas de veredicto propias de cada tradición.
- La distribución de GOOD, BAD y NEUTRAL para cada tradición.
- Cuántos casos fueron unánimes (los ocho valores centrales iguales) y cuántos no.
- Para cada caso, cómo se agruparon los ocho motores por valor central, incluidas todas las pluralidades empatadas. El informe no elige un ganador ni etiqueta un grupo como «acuerdo».

Con `--engine`, el `schema_version` del JSON pasa a `"2"` y cada caso incorpora un documento de resultado de perfil. Las distribuciones y la concordancia usan solo los motores seleccionados. Un perfil de un solo motor establece `single_engine: true`, `cross_tradition_agreement_applicable: false` y `agreement_scope: "not_applicable_single_engine"`, y conserva las distribuciones individuales de veredictos y valores centrales pero no informa estadísticas de unanimidad. Un motor seleccionado indeterminado se registra por separado y nunca se cuenta como `NEUTRAL`. Un caso inválido se aísla y no descarta los demás. Sin `--engine`, la forma de la versión 1 no cambia.

El acuerdo es un recuento de estos casos, no una medida de corrección, y no una frecuencia estadística.

## Repetir registros de auditoría

`morals replay FILE` vuelve a ejecutar las premisas registradas con el perfil registrado, vuelve a aplicar la política del proveedor e informa comparaciones campo por campo. La coincidencia estricta es la predeterminada: veredictos, decisión, perfil, versión de política, versión del paquete, revisión del motor, identidades de contrato, metadatos de revisión y versión del contrato de premisas deben coincidir.

```sh
morals replay report_audit.json
morals replay report_audit.json --allow-semantic-match
```

`--allow-semantic-match` acepta veredictos, decisión, perfil y política coincidentes con deriva de metadatos, imprime una advertencia y sale con 0. Una discrepancia semántica o un registro inválido o no admitido falla en ambos modos. Una implementación propia registrada, un motor no registrado o una identidad de implementación distinta no se admiten y nunca se sustituyen por código canónico. El registro histórico real de v0.5.0 incluido en los ejemplos sirve para comprobar la migración: la repetición estricta sale con 1 porque su revisión difiere, mientras que la opción explícita acepta la coincidencia semántica con una advertencia.

La repetición valida estrictamente las premisas registradas y exige una ida y vuelta exacta del caso completo. Una coincidencia semántica es reproducibilidad, no autenticación del registro.

## Para desarrolladores

`run` y `validate` necesitan exactamente una entrada: un archivo JSON, `-` para la entrada estándar, o `--case NAME`. Una entrada ausente es un error de uso (salida 2); el comando no esperará en silencio en la entrada estándar.

```sh
morals run case.json
cat case.json | morals run -
morals run --case trolley_switch --format json --output result.json
```

La salida va a la salida estándar por defecto. `-o/--output FILE` escribe en un archivo y se niega a sobrescribir la propia entrada del comando. Los formatos son `text` (el predeterminado), `json` y `markdown` para `run`, `analyze`, `replay`, `engines` y `cases`; `validate` admite `text` y `json`. El informe Markdown de `run` incluye las premisas efectivas, la versión y la revisión del código fuente del motor, la tabla de veredictos y cualquier nota de consistencia, así que se puede reproducir por sí solo. `analyze -f json` es el documento de suficiencia versionado completo; el texto y Markdown son vistas deterministas de la misma evidencia.

`--case NAME` solo acepta el nombre de un caso público incluido. Nunca abre una ruta del sistema de archivos; `load_bundled_case` rechaza rutas y recorridos con `ValueError`.

Un veredicto desfavorable sigue saliendo con 0. Un problema de ejecución sale con 1. Un problema de uso sale con 2. Con `--format json`, un error de ejecución aparece en la salida estándar de error como `{"error": "..."}`, para que un script pueda analizarlo.

## Para agentes de IA

Descubre los casos, lee el esquema, valida y ejecuta:

```sh
morals cases --format json
morals schema
morals validate --case trolley_switch --format json
morals run --case trolley_switch --format json
morals new --case trolley_switch -o my_case.json
morals compare my_case.json my_case.json --format json
```

`morals schema` imprime JSON Schema draft-07 generado a partir de las enumeraciones y dataclasses del propio motor. `validate` usa las mismas reglas que `run`, informa todos los problemas a la vez y rechaza campos desconocidos. Eso es más estricto que el deserializador de Python, que ignora las claves desconocidas y se detiene en el primer error.

El resultado JSON es un documento con versión:

```json
{
  "schema_version": "1",
  "case": {"name": "trolley_switch", "premises": {"action_description": "..."}},
  "engine": {"version": "0.7.0", "revision": "sha256 of the engine sources"},
  "verdicts": {"Kantian": {"value": "Permissible", "core": "GOOD", "quality": "..."}},
  "consistency": []
}
```

Las premisas se repiten tal como las recibió el motor, y se registran la versión del motor y la revisión del código fuente, así que una ejecución puede reproducirse. Las claves `value`/`core`/`quality` coinciden con el registro de auditoría que verifica `morals replay`.

## Los mismos pasos desde un script

Este programa completo ejecuta la CLI en un subproceso y lee el resultado:

```python
{% include generated/examples/cli_run.py.txt %}
```

Instala el paquete (`python3 -m pip install objective-morality`) o usa una copia editable (`pip install -e .`) y ejecuta:

```sh
python3 cli_run.py
```

Salida esperada:

{% include generated/cli-run-output.md %}

Este segundo programa escribe un caso y compara dos evaluaciones:

```python
{% include generated/examples/cli_compare.py.txt %}
```

Ejecútalo de la misma forma:

```sh
python3 cli_compare.py
```

Salida esperada:

{% include generated/cli-compare-output.md %}

Este tercer programa completo varía una premisa:

```python
{% include generated/examples/cli_sweep.py.txt %}
```

Ejecútalo de la misma forma:

```sh
python3 cli_sweep.py
```

Espera:

{% include generated/cli-sweep-output.md %}

Este cuarto programa completo evalúa tres casos por lotes:

```python
{% include generated/examples/cli_batch.py.txt %}
```

Ejecútalo de la misma forma:

```sh
python3 cli_batch.py
```

Espera:

{% include generated/cli-batch-output.md %}

## Códigos de salida

| Código | Significado |
| --- | --- |
| 0 | Éxito, incluido cualquier veredicto moral y cualquier decisión indeterminada; también un análisis válido con evidencia no admitida, condicional, incompleta, desconocida o de contraejemplo, y una parada suave del presupuesto de análisis |
| 1 | Error de ejecución: archivo ilegible, UTF-8 inválido, JSON inválido o demasiado anidado, un número demasiado grande para analizar o evaluar, un caso, una evaluación o un documento de dominio, prior o costos inválido, familia o versión de documento no admitida, selección de motor desconocida, discrepancia en la reproducción, fallo al escribir, negativa a sobrescribir sin `--force`, colisión entrada/salida, un barrido que no se puede construir, un lote con al menos un caso fallido o indeterminado, una parada dura del presupuesto de análisis, o un `analyze --require-determined` incumplido |
| 2 | Error de uso: entrada ausente o en conflicto, entradas de comparación mezcladas, un token de `--engine` vacío, un dominio de barrido inválido, límite de evaluaciones superado, opción desconocida, entradas de análisis en conflicto, `--domain` con `--preset`, desajuste de prior/costo o uso con varios motores, contraste con varios motores, o una anulación de `--budget` inválida |

## Páginas relacionadas

- [Referencia del proyecto]({{ '/es/reference/' | relative_url }}#cli) — cada comando, opción y contrato.
- [Analizar un caso]({{ '/es/guides/analyze/' | relative_url }}) — informes de suficiencia, dominios explícitos, modelos de adquisición, pruebas simbólicas y agotamiento de recursos.
- [Escribe tu primer caso ético]({{ '/es/write-a-case/' | relative_url }}) — construye un caso en Python.
- [Agregar un caso]({{ '/es/guides/add-a-case/' | relative_url }}) — la ruta de solo JSON.
- [Integrar el motor]({{ '/es/guides/ai-guardrail/' | relative_url }}) — registros de auditoría y reproducción.
