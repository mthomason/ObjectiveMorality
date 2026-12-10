---
layout: landing
lang: es-419
locale: es_419
title: "Escribe tu primer caso ético"
description: "Explora dos casos resueltos, cambia una premisa y explica por qué cambió el veredicto del motor."
permalink: /es/write-a-case/
---

> **Aviso de versión (0.8.0).** Esta página es una traducción de la documentación 0.7, que
> describía ocho motores. La versión 0.8.0 preparada usa un perfil canónico de 28 motores y el
> documento de caso con premisas por clave. Consulta la [página equivalente en inglés]({{ '/write-a-case/' | relative_url }})
> para la referencia autoritativa de 0.8.0 hasta que esta traducción se actualice.


# Escribe tu primer caso ético

Prometiste cubrir el turno de biblioteca de una amiga. Una compañera de clase te pide ayuda para estudiar y te vas a ayudarla sin organizar quién cubra el turno. El turno de tu amiga queda sin cubrir y tu compañera recibe la ayuda que pidió. ¿Hiciste algo mal?

Dos deberes tiran en direcciones distintas. **Beneficence (beneficencia)** es el deber de ayudar a los demás. **Fidelity (fidelidad)** es el deber de cumplir las promesas. La pregunta interesante no es si existe uno de esos deberes, sino cómo deben sopesarse. Empieza con una predicción y luego mira lo que dice el motor.

## Explora dos casos resueltos

Escribe tu predicción: en la historia original, ¿debería el modelo Rossian (rossiano) decir que la acción es **Permissible (permisible)** o **Impermissible (no permisible)**? Después, revela los veredictos del motor para la historia original y para una versión en la que tu amiga te dice que ya no hace falta que cubras su turno.

<details>
<summary>Revela los veredictos del motor para ambas versiones</summary>

{% include case-verdicts.html first="library_shift" label="Promesa original" second="library_shift_released" other="Tu amiga te libera" caption="La misma historia con un hecho cambiado" model_label="Modelo" inspect_label="Inspecciona las premisas en GitHub" %}

</details>

La primera columna es la historia original. La segunda columna es la misma historia con un hecho cambiado: tu amiga te dice que ya no hace falta que cubras su turno. Solo un modelo cambia su veredicto. Los demás se mantienen porque este ejercicio solo aporta premisas para el argumento de los deberes; los otros modelos usan sus valores predeterminados.

### Qué cambió y por qué

1. **Qué hecho cambió.** En la historia original, te fuiste antes de que tu amiga te liberara de la promesa. En la segunda versión, tu amiga te dice que ya no hace falta que cubras su turno. Ese es el único hecho que cambió.

2. **Cómo lo convertiste en una premisa.** El modelo Rossian no lee la descripción en inglés. Lee `MoralContext.duty_assessment` (evaluación de deberes). En el caso original, la premisa es:
   ```python
   duties_upheld = [DutyType.BENEFICENCE]
   duties_violated = [DutyType.FIDELITY]
   ```
   En el caso con la liberación, tu amiga te dice que ya no hace falta que cubras su turno. La promesa queda cancelada, no cumplida, así que la premisa pasa a ser:
   ```python
   duties_upheld = [DutyType.BENEFICENCE]
   duties_violated = []
   ```
   La beneficencia sigue cumplida en ambos. La lista de deberes violados es donde entra el hecho cambiado en el modelo.

3. **Por qué cambió el veredicto rossiano.** En el horizonte temporal medio predeterminado, la beneficencia tiene un peso de 6 y la fidelidad un peso de 9. Como el agente es una amiga, la fidelidad gana 3 más, hasta 12. En el caso original, el deber violado pesa 12 frente a 6 cumplidos. La diferencia es 6, que supera el margen de incertidumbre de 4 de este caso, así que el modelo devuelve **Impermissible** (no permisible). En el caso con la liberación no se viola nada: 6 cumplidos frente a 0 violados, con un margen de incertidumbre de 3. El modelo devuelve **Permissible** (permisible). Los pesos son elecciones de quien escribió el software; puedes cuestionarlos en tu trabajo.

Ese es todo el método. Un hecho cambia, tú indicas qué premisa cambia y el motor muestra qué veredicto se sigue de qué modelo.

## Elige tu ruta

Puedes detenerte aquí y usar la comparación en un trabajo, o dar uno de estos dos pasos.

### Ejecuta estos casos en tu computadora

Esta ruta ejecuta los dos casos anteriores como programas de Python y guarda sus entradas como JSON.

#### Qué necesitas

- Una computadora con **Python 3.11 o posterior**. Compruébalo abriendo una terminal y ejecutando `python3 --version` (macOS) o `py --version` (Windows). Si ninguno funciona, instala Python desde [python.org](https://www.python.org/downloads/).
- Un editor de texto. VS Code, TextEdit en modo texto sin formato y Notepad funcionan.
- Una terminal. En macOS, abre **Terminal** desde Spotlight. En Windows, abre **PowerShell** desde el menú Inicio.

#### Obtén el paquete

Instala el paquete publicado:

```sh
python3 -m pip install objective-morality
```

Luego descarga `docs/assets/examples/study_case.py` y `docs/assets/examples/released_shift.py` del repositorio (o cópialos desde un clon) en cualquier carpeta desde la que puedas ejecutarlos. Los scripts importan el paquete `morals` instalado.

Si prefieres una copia completa sin instalar, [descarga el ZIP del proyecto](https://github.com/mthomason/ObjectiveMorality/archive/refs/heads/main.zip) o ejecuta `git clone https://github.com/mthomason/ObjectiveMorality.git`. En ese caso, mantén los scripts de ejemplo junto a la carpeta `morals` para que la importación funcione.

#### Ejecuta los dos casos

Copia `docs/assets/examples/study_case.py` y `docs/assets/examples/released_shift.py` en la carpeta desde la que vas a ejecutar. Si instalaste el paquete, los scripts pueden ejecutarse desde cualquier lugar; si usas una copia sin instalar, mantenlos junto a la carpeta `morals`. El programa original completo es:

```python
{% include generated/examples/study_case.py.txt %}
```

Ejecútalo desde la carpeta del proyecto:

```sh
python3 study_case.py
```

En Windows, usa `py study_case.py`. Espera:

{% include generated/study-case-output.md %}

Ahora ejecuta la versión con la liberación:

```sh
python3 released_shift.py
```

Espera:

{% include generated/released-shift-output.md %}

La demostración completa de nueve casos es opcional:

```sh
python3 -m morals demo
```

Ejecuta nueve casos seleccionados e imprime los veredictos, las agrupaciones bueno/malo/neutral y un informe de consistencia. El repositorio incluye 15 casos; la demostración es una selección, no un inventario. No la necesitas para seguir esta guía.

### Escribe un caso propio

Copia `study_case.py` como `my_first_case.py` y ábrelo en tu editor. El programa tiene cinco partes:

- **Las importaciones** traen los tipos de contexto, el ejecutor y el gestor de JSON.
- **`MoralContext`** contiene la historia y las premisas. `action_description` es principalmente para personas, pero el modelo de ética del cuidado (Ethics of Care) también lee palabras relacionadas con el cuidado, como help, protect y support.
- **`Agent`** registra quién actuó y qué relación tiene. `AgentType.FRIEND` da al modelo Rossian su modificador de amistad.
- **`DutyAssessment`** enumera los deberes cumplidos y violados. Aquí es donde entra el hecho cambiado.
- **`MoralEngineRunner`** ejecuta los ocho modelos. `results` es un diccionario; `value_str` es la etiqueta y `core` la agrupa en GOOD, BAD o NEUTRAL.
- **`MoralContextManager`** guarda las entradas como JSON para que otra persona pueda reproducir el caso.

#### Cambia una premisa

Haz tres cambios en `my_first_case.py`:

1. Cambia la descripción para registrar que tu amiga te dice que ya no hace falta que cubras su turno.
2. Cambia `duties_violated=[DutyType.FIDELITY]` por `duties_violated=[]`.
3. Cambia el nombre de guardado a `"my_released_shift"` para conservar ambos archivos JSON.

Ejecuta tu archivo editado:

```sh
python3 my_first_case.py
```

Espera:

{% include generated/released-shift-output.md %}

La versión de referencia incluida en el repositorio es `released_shift.py`. Es el mismo programa después de esos tres cambios; ejecútalo con `python3 released_shift.py` si quieres comparar tu archivo con él.

```python
{% include generated/examples/released_shift.py.txt %}
```

Intenta cambiar solo la descripción en inglés en otra copia. **Para este ejercicio rossiano**, el veredicto no cambia, porque el modelo Rossian lee `duty_assessment`, no la prosa. Eso no es una regla general: el modelo de ética del cuidado lee `action_description` en busca de palabras relacionadas con el cuidado, como help, protect y support, así que reescribir la descripción puede cambiar el veredicto de ese modelo. Mantén el ejercicio centrado en Ross; la [referencia completa]({{ '/es/reference/' | relative_url }}#the-data-model) enumera qué modelos leen qué campos.

Dos preguntas de usuario formuladas de manera distinta todavía pueden evaluarse con el mismo caso guardado. Si un agente reescribe la descripción del caso, habrá cambiado parte de la entrada del motor. Esa es la lección que debes llevar a tu trabajo: un argumento moral tiene que decir qué premisa cambia y por qué.

#### Abre el JSON guardado

El programa guarda `moral_data/my_library_shift.json` (o `my_released_shift.json`). El archivo contiene las mismas premisas que aportaste, en una forma que otro programa puede cargar. El [library_shift.json](https://github.com/mthomason/ObjectiveMorality/blob/main/morals/data/cases/library_shift.json) incluido en el repositorio tiene la misma estructura. La [referencia completa]({{ '/es/reference/' | relative_url }}) explica cada campo, y [Añadir un caso]({{ '/es/guides/add-a-case/' | relative_url }}) muestra la ruta completa de solo JSON.

#### Convierte la salida en un argumento

Un párrafo útil para la tarea responde cuatro preguntas:

1. **¿Qué predije?**
2. **¿Qué premisa codifiqué?**
3. **¿Qué regla explica el resultado?**
4. **¿Qué podría impugnar una persona razonable?**

En el caso del turno, podrías aceptar que la liberación de una promesa importa y a la vez cuestionar el peso extra que se asigna a la amistad. Cita tu lectura asignada para la posición del filósofo. Cita Objective Morality para el comportamiento que observaste, indicando el caso y el commit de Git que ejecutaste. Incluye las entradas guardadas para que otra persona pueda repetir la comparación.

#### Comparte y reutiliza

Tu compañera puede poner el archivo guardado en su propia carpeta `moral_data` y ejecutar este script completo junto al README:

```python
from morals import MoralContextManager, MoralEngineRunner

manager = MoralContextManager()
case = manager.load_context("my_library_shift")
runner = MoralEngineRunner()
results = runner.run_engines("library_shift", case)
runner.display_results("library_shift", case, results)
```

Para poner el caso en la aplicación misma, sigue el patrón de [Añadir un caso]({{ '/es/guides/add-a-case/' | relative_url }}) o [Añadir un marco]({{ '/es/guides/add-a-framework/' | relative_url }}).

## Solución de problemas

| Problema | Qué comprobar |
| --- | --- |
| `python3: command not found` | Instala Python 3.11 o posterior. En Windows, prueba `py` en lugar de `python3`. |
| `ModuleNotFoundError: No module named 'morals'` | El script debe estar junto a la carpeta `morals`. Ejecuta el comando desde la carpeta del proyecto. |
| `No such file or directory` | Pon entre comillas las rutas que contengan espacios. Comprueba que estás en la carpeta del proyecto con `ls` (macOS) o `dir` (Windows). |
| `IndentationError` o `TabError` | Python es sensible a la indentación. Usa tabulaciones de forma coherente; no mezcles tabulaciones y espacios. |
| `FileNotFoundError` para un archivo JSON | Ejecuta desde la carpeta del proyecto. El gestor crea `moral_data` junto al script, así que la ruta depende de dónde lo ejecutes. |
| Un caso JSON no carga | Todas las claves son obligatorias excepto `individual_impact`; los nombres de las enumeraciones distinguen mayúsculas y minúsculas. |
| Los veredictos parecen idénticos | Para el ejercicio rossiano, comprueba que cambiaste `duties_violated`, no solo la descripción en inglés. |

## Qué deberías poder explicar

Después de los dos casos resueltos, ¿puedes explicar con tus propias palabras **qué hecho cambió**, **qué premisa elegiste cambiar por ese motivo** y **por qué el motor devolvió un veredicto distinto**? Si puedes, has hecho el ejercicio. Si uno de esos tres pasos te resulta confuso, vuelve a leer ese paso arriba; es la parte que un trabajo te pedirá defender.

Esta pregunta también es el estándar de revisión de esta página. Los comentarios reales de una persona nueva en el proyecto se recopilan por separado y nunca se inventan.

## Adónde ir después

- [Referencia completa del proyecto]({{ '/es/reference/' | relative_url }}) — cada clase, campo, enumeración, regla de motor y campo JSON.
- [Añadir un caso]({{ '/es/guides/add-a-case/' | relative_url }}) — un caso mínimo, un caso completamente especificado y la ruta de solo JSON.
- [Añadir un marco]({{ '/es/guides/add-a-framework/' | relative_url }}) — implementa y registra un motor nuevo.
- [Integra el motor]({{ '/es/guides/ai-guardrail/' | relative_url }}) — usa el motor como guardrail de autorización (control de seguridad) con un registro de auditoría reproducible.
- [Explora los casos]({{ '/es/cases/' | relative_url }}) — más comparaciones curadas.
- [Hoja de ruta]({{ '/es/roadmap/' | relative_url }}) — lo hecho y lo próximo.
