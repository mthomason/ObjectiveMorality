---
layout: landing
lang: es-419
locale: es_419
title: "Usar la línea de comandos"
description: "Evalúa un caso, valida entradas y lee un resultado legible por máquina sin escribir Python."
permalink: /es/guides/cli/
---

# Usar la línea de comandos

El comando `morals` ejecuta los mismos ocho motores que la biblioteca de Python, un caso a la vez. Está pensado para tres lectores: un estudiante de filosofía que quiere un veredicto sin escribir código, un desarrollador que quiere un resultado JSON estable y un agente de IA que necesita descubrir el formato de entrada y comprobar su propio trabajo.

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
| `morals run INPUT` | Evalúa un caso. `INPUT` es un archivo JSON, `-` para la entrada estándar, o `--case NAME`. |
| `morals validate INPUT` | Valida las entradas sin evaluarlas. |
| `morals new [--case NAME]` | Escribe una plantilla de caso válida y editable, o exporta un caso público incluido. |
| `morals compare INPUT INPUT` | Compara las premisas y los ocho veredictos de dos casos. |
| `morals schema` | Imprime el JSON Schema para una entrada de caso. |
| `morals replay FILE` | Reproduce y verifica un registro de auditoría guardado. |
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

La comparación informa diferencias observadas, no causas. Cuando cambian varias premisas a la vez, no identifica ninguna de ellas como la causa de un veredicto cambiado.

## Para desarrolladores

`run` y `validate` necesitan exactamente una entrada: un archivo JSON, `-` para la entrada estándar, o `--case NAME`. Una entrada ausente es un error de uso (salida 2); el comando no esperará en silencio en la entrada estándar.

```sh
morals run case.json
cat case.json | morals run -
morals run --case trolley_switch --format json --output result.json
```

La salida va a la salida estándar por defecto. `-o/--output FILE` escribe en un archivo y se niega a sobrescribir la propia entrada del comando. Los formatos son `text` (el predeterminado), `json` y `markdown` para `run`, `replay`, `engines` y `cases`; `validate` admite `text` y `json`. El informe Markdown de `run` incluye las premisas efectivas, la versión y la revisión del código fuente del motor, la tabla de veredictos y cualquier nota de consistencia, así que se puede reproducir por sí solo.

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
  "engine": {"version": "0.4.0", "revision": "sha256 of the engine sources"},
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

Ejecútalo con el proyecto en la ruta de importación, o después de `pip install -e .`:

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

## Códigos de salida

| Código | Significado |
| --- | --- |
| 0 | Éxito, incluido cualquier veredicto moral |
| 1 | Error de ejecución: archivo ilegible, UTF-8 inválido, JSON inválido o demasiado anidado, un número demasiado grande para analizar o evaluar, caso inválido, discrepancia en la reproducción, fallo al escribir, negativa a sobrescribir sin `--force`, colisión entrada/salida |
| 2 | Error de uso: entrada ausente o en conflicto, entradas de comparación mezcladas, opción desconocida |

## Páginas relacionadas

- [Referencia del proyecto]({{ '/es/reference/' | relative_url }}#cli) — cada comando, opción y contrato.
- [Escribe tu primer caso ético]({{ '/es/write-a-case/' | relative_url }}) — construye un caso en Python.
- [Agregar un caso]({{ '/es/guides/add-a-case/' | relative_url }}) — la ruta de solo JSON.
- [Integrar el motor]({{ '/es/guides/ai-guardrail/' | relative_url }}) — registros de auditoría y reproducción.
