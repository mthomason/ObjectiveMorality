---
layout: landing
lang: es-419
locale: es_419
title: "Escribe tu primer caso ético"
description: "Explora dos casos resueltos, cambia una premisa y explica por qué cambió el veredicto del motor."
permalink: /es/write-a-case/
---

# Escribe tu primer caso ético

Prometiste cubrir el turno de biblioteca de un amigo. Un compañero te pide ayuda para estudiar y te vas a ayudar sin organizar quién cubra el turno. El turno de tu amigo queda sin cubrir y tu compañero recibe la ayuda que pidió. ¿Hiciste algo malo?

Dos deberes tiran en direcciones distintas. **Beneficence (beneficencia)** es el deber de ayudar a otros. **Fidelity (fidelidad)** es el deber de cumplir promesas. La pregunta interesante no es si existe uno u otro deber, sino cómo deben sopesarse. Empieza con una predicción y luego mira lo que dice el motor.

Esta guía usa el documento canónico de caso con premisas por clave. Un caso aporta solo las premisas que evaluó. Una premisa ausente es desconocida, no cero, falsa ni neutral.

**¿Prefieres no editar JSON?** También puedes crear un caso respondiendo preguntas. Instala el extra
opcional y ejecuta `morals new --interactive`; la
[guía de Veinte preguntas]({{ '/es/guides/interactive/' | relative_url }}) recorre el flujo. El
resultado es el mismo documento con claves que se usa abajo, así que puedes empezar de forma
interactiva y luego editar el archivo guardado.

## Explora dos casos resueltos

Anota tu predicción: en la historia original, ¿debería el motor Rossian decir que la acción está **prima facie overridden** (prima facie invalidada) o **not overridden** (no invalidada)? Luego revela los veredictos del motor para la historia original y para una versión en la que tu amigo te libera de la promesa.

<details>
<summary>Revela los veredictos Rossian de ambas versiones</summary>

| Caso | Veredicto Rossian | Significado |
| --- | --- | --- |
| Promesa original | Prima Facie Overridden (BAD) | Un deber violado listado pesa más que los deberes respetados |
| El amigo te libera | Not Overridden (GOOD) | Ningún deber violado listado pesa más que los deberes respetados |

Solo el motor Rossian queda determinado en estos dos documentos, porque los documentos aportan únicamente los deberes y grados que lee el contrato Rossian. Los demás motores están **indeterminados**, no estables ni neutrales: sus premisas no se aportaron. Indeterminado es un estado válido.

</details>

### Qué cambió y por qué

1. **Qué hecho cambió.** En la historia original, te fuiste antes de que tu amigo te liberara de la promesa. En la segunda versión, tu amigo te liberó primero. Ese es el único hecho que cambió.

2. **Cómo lo convertiste en una premisa.** El motor Rossian no lee la descripción en inglés. Lee las listas de deberes y sus grados ordinales. En el caso original, las premisas incluyen:
   ```json
   "duty_assessment.duties_upheld": {"value": ["BENEFICENCE"]},
   "duty_assessment.duties_violated": {"value": ["FIDELITY"]},
   "rossian.upheld_degrees": {"value": {"BENEFICENCE": "MODERATE"}},
   "rossian.violated_degrees": {"value": {"FIDELITY": "MODERATE"}}
   ```
   En el caso liberado, la promesa queda dispensada, así que la lista de deberes violados y su mapeo de grados quedan vacíos:
   ```json
   "duty_assessment.duties_upheld": {"value": ["BENEFICENCE"]},
   "duty_assessment.duties_violated": {"value": []},
   "rossian.upheld_degrees": {"value": {"BENEFICENCE": "MODERATE"}},
   "rossian.violated_degrees": {"value": {}}
   ```
   La beneficencia se mantiene respetada en ambos casos. La lista de deberes violados es donde entra el hecho modificado.

3. **Por qué cambió el veredicto Rossian.** La regla Rossian corregida no asigna pesos cardinales ni suma los dos lados. Aplica un orden parcial ordinal. La fidelidad es un deber de obligación perfecta. En igual grado, una obligación perfecta pesa más que la beneficencia. En el caso original, el único deber violado es la fidelidad, y toda tendencia violada supera a toda tendencia respetada, así que el veredicto es **Prima Facie Overridden**. En el caso liberado no se viola nada, así que el veredicto es **Not Overridden**. Los grados son elecciones de modelado gruesas del autor del software; puedes cuestionarlas en tu trabajo.

Ese es todo el método. Un hecho cambia, declaras qué premisa cambia y el motor muestra qué veredicto se sigue.

## Elige tu ruta

Puedes detenerte aquí y usar la comparación en un trabajo, o dar uno de dos pasos siguientes.

### Ejecuta estos casos en tu computadora

Esta ruta ejecuta los dos casos anteriores como documentos JSON con el comando `morals`.

#### Qué necesitas

- Una computadora con **Python 3.11 o posterior**. Compruébalo abriendo una terminal y ejecutando `python3 --version` (macOS) o `py --version` (Windows). Si ninguno funciona, instala Python desde [python.org](https://www.python.org/downloads/).
- Un editor de texto. VS Code, TextEdit en modo texto sin formato y Notepad sirven.
- Una terminal. En macOS, abre **Terminal** desde Spotlight. En Windows, abre **PowerShell** desde el menú Inicio.

#### Obtén el paquete

Instala el paquete publicado:

```sh
python3 -m pip install objective-morality
```

La versión publicada 0.9.0 contiene el flujo canónico con claves de esta guía. Si prefieres trabajar desde un clon del código, clona el repositorio e instálalo en modo editable:

```sh
git clone https://github.com/mthomason/ObjectiveMorality.git
cd ObjectiveMorality
python3 -m pip install -e ".[dev]"
```

#### Guarda los dos casos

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

Guarda esto como `library_shift_released.json`:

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

#### Ejecuta los dos casos

```sh
python3 -m morals run library_shift.json --engine rossian --detail verbose
```

El informe incluye la línea Rossian (puede ajustarse en tu terminal):

```text
Rossian: Prima Facie Overridden - A listed violated duty outweighs the upheld duties ...
```

Luego ejecuta la versión liberada:

```sh
python3 -m morals run library_shift_released.json --engine rossian --detail verbose
```

La línea del veredicto pasa a ser:

```text
Rossian: Not Overridden - No listed violated duty outweighs the upheld duties ...
```

La demostración es opcional:

```sh
python3 -m morals demo
```

Carga los dos documentos del tranvía con claves e imprime un informe de evaluación para cada uno a través de 13 tradiciones seleccionadas. El repositorio incluye 35 casos públicos con claves; la demostración es una comparación enfocada del tranvía, no un inventario. No la necesitas para seguir esta guía.

#### Lee el informe JSON

Añade `--format json` a cualquiera de los comandos:

```sh
python3 -m morals run library_shift.json --engine rossian --format json
```

El documento JSON es un `evaluation-report`. Registra la etiqueta del caso, la acción, cada premisa aportada y su tipo de evaluación, el perfil seleccionado, el veredicto Rossian determinado con su proyección central, y la versión del motor y la revisión del código fuente. La proyección central es una conveniencia de comparación con pérdida, no el veredicto Rossian mismo.

### Escribe tu propio caso

Copia `library_shift.json` como `my_first_case.json` y ábrelo en tu editor. El documento tiene cinco partes:

- **`format` y `version`** declaran la familia del documento de caso con claves.
- **`label`** nombra el caso en el informe.
- **`action`** cuenta la historia. El motor Rossian no la lee, pero se registra y se pasa a los motores.
- **`premises`** asigna cada clave de premisa evaluada a exactamente una entrada: un valor exacto, una restricción o una razón de inaplicabilidad. Las claves ausentes son desconocidas.
- **Las claves Rossian** son las dos listas de deberes y los dos mapeos de grados. Un grado es `SLIGHT`, `MODERATE` o `SERIOUS`; cada deber listado necesita uno.

#### Cambia una premisa

Haz tres cambios en `my_first_case.json`:

1. Cambia el texto de la acción para registrar que tu amigo te liberó.
2. Cambia `"duty_assessment.duties_violated": {"value": ["FIDELITY"]}` por `{"value": []}`, y `"rossian.violated_degrees": {"value": {"FIDELITY": "MODERATE"}}` por `{"value": {}}`.
3. Cambia la etiqueta a `"my_released_shift"` para conservar ambos informes.

Valida y ejecuta tu archivo editado:

```sh
python3 -m morals validate my_first_case.json --engine rossian
python3 -m morals run my_first_case.json --engine rossian
```

Las versiones de referencia incluidas son `library_shift.json` y `library_shift_released.json` de arriba; compara tu archivo con ellas si el veredicto no es el esperado.

Prueba a cambiar solo el texto de la acción en otra copia. **Para este ejercicio Rossian**, el veredicto no cambia, porque el motor Rossian lee las listas de deberes y los grados, no la prosa. Eso no es una regla general para todos los motores: el motor corregido de ética del cuidado lee los tipos de relación y el impacto particular registrado para cada persona cuidada, así que cambiar esas premisas puede cambiar su veredicto. La guía antigua de 0.6 describía palabras clave de cuidado en la descripción; el motor corregido ya no las lee. Mantén el ejercicio centrado en Rossian; la [referencia completa]({{ '/es/reference/' | relative_url }}#the-canonical-engine-profile) lista qué premisas lee cada motor.

Dos preguntas de usuario formuladas de manera distinta todavía pueden evaluarse contra el mismo caso guardado. Si un agente reescribe el texto de la acción, ha cambiado parte de la entrada del motor, aunque el veredicto Rossian no se vea afectado. Esa es la lección que debes llevar a tu trabajo: un argumento moral tiene que decir qué premisa cambia y por qué.

#### Abre el JSON guardado

El archivo del caso contiene las mismas premisas que aportaste, en una forma que otro programa puede cargar. Los documentos incluidos con claves en `morals/data/cases_v2/` tienen la misma forma. La [referencia completa]({{ '/es/reference/' | relative_url }}#the-case-document) explica cada campo, y [Agregar un caso]({{ '/es/guides/add-a-case/' | relative_url }}) muestra la ruta solo JSON.

#### Convierte la salida en un argumento

Un párrafo útil de tarea responde cuatro preguntas:

1. **¿Qué predije?**
2. **¿Qué premisa codifiqué?**
3. **¿Qué regla explica el resultado?**
4. **¿Qué podría discutir una persona razonable?**

En el caso del turno, podrías aceptar que la liberación de una promesa importa y a la vez cuestionar si la fidelidad debe siempre pesar más que la beneficencia en igual grado. Cita tu lectura asignada para la posición del filósofo. Cita Objective Morality por el comportamiento que observaste, nombrando el caso y el commit de Git que ejecutaste. Incluye las entradas guardadas para que otra persona pueda repetir la comparación.

#### Comparte y reutiliza

Tu compañero puede ejecutar tu archivo de caso directamente:

```sh
python3 -m morals run my_first_case.json --engine rossian
```

O exportarlo en JSON y ejecutarlo en otro lugar. El documento de caso es portátil; no contiene rutas específicas de la máquina. Para agregar un caso al paquete, sigue el patrón de [Agregar un caso]({{ '/es/guides/add-a-case/' | relative_url }}) o [Agregar un marco]({{ '/es/guides/add-a-framework/' | relative_url }}).

### Deja que el motor te pregunte

Si las claves de premisas y el JSON te estorban, el flujo interactivo plantea las mismas
evaluaciones como preguntas. Es la forma más rápida de pasar de una historia a un caso ejecutable:

```sh
python3 -m pip install 'objective-morality[interactive]'
morals new --interactive --engine rossian -o my_first_case.json
```

Responde lo que sepas, omite el resto y guarda. Abre `my_first_case.json` después y verás las claves
y valores canónicos que produjeron tus respuestas. La
[guía de Veinte preguntas]({{ '/es/guides/interactive/' | relative_url }}) explica los controles y el
comportamiento adaptativo.

## Solución de problemas

| Problema | Qué comprobar |
| --- | --- |
| `python3: command not found` | Instala Python 3.11 o posterior. En Windows, prueba `py` en lugar de `python3`. |
| `ModuleNotFoundError: No module named 'morals'` | Instala el paquete o ejecuta desde un clon con el paquete `morals` en la ruta de importación. |
| `No such file or directory` | Pon entre comillas las rutas con espacios. Comprueba que estás en la carpeta que contiene el archivo JSON. |
| `The case document is not valid` | Lee el campo indicado. Cada entrada necesita exactamente uno de `value`, `constraint` o `inapplicable`. |
| `Unknown premise key` | El perfil seleccionado no declara la clave. Compruébalo con `morals requirements --engine rossian`. |
| El veredicto es `INSUFFICIENT_INFORMATION` | Un deber listado no tiene grado en el mapeo correspondiente. Aporta uno. |
| El veredicto es `JUDGMENT_REQUIRED` | Los deberes listados entran en conflicto y el orden parcial no los clasifica. El motor no inventa un peso. |
| Los motores están indeterminados | El caso no aporta todas las premisas que esos motores leen. Es un resultado válido, no un error. |
| Los veredictos parecen idénticos | Para el ejercicio Rossian, comprueba que cambiaste tanto la lista de deberes violados como su mapeo de grados. |

## Qué deberías poder explicar

Después de los dos casos resueltos, ¿puedes explicar con tus propias palabras **qué hecho cambió**, **qué premisa elegiste cambiar por ello** y **por qué el motor devolvió un veredicto distinto**? Si puedes, has hecho el ejercicio. Si alguno de esos tres pasos te resulta difuso, vuelve a leerlo arriba; es la parte que un trabajo te pedirá defender.

Esta pregunta también es el estándar de revisión de esta página. Los comentarios reales de una persona nueva se recopilan por separado y nunca se inventan.

## Adónde ir después

- [Referencia completa del proyecto]({{ '/es/reference/' | relative_url }}) — cada motor, premisa, estado, campo de informe y familia JSON.
- [Agregar un caso]({{ '/es/guides/add-a-case/' | relative_url }}) — un caso mínimo, un caso completamente especificado y la ruta solo JSON.
- [Agregar un marco]({{ '/es/guides/add-a-framework/' | relative_url }}) — implementa y registra un motor nuevo.
- [Integra el motor]({{ '/es/guides/ai-guardrail/' | relative_url }}) — usa el motor como barrera de autorización con un registro de auditoría reproducible.
- [Explora los casos]({{ '/es/cases/' | relative_url }}) — más comparaciones seleccionadas.
- [Hoja de ruta]({{ '/es/roadmap/' | relative_url }}) — lo hecho y lo que viene.
