---
layout: landing
lang: es-419
locale: es_419
title: "Responder veinte preguntas"
description: "Crea un caso de forma interactiva: elige tradiciones, responde preguntas sencillas generadas a partir de los contratos de premisas, revisa tus respuestas y guarda un caso con claves y un informe de evaluación."
permalink: /es/guides/interactive/
---

# Responder veinte preguntas

No necesitas escribir Python ni JSON para crear un caso. `morals new --interactive` formula preguntas
sencillas generadas a partir de los contratos de premisas de las tradiciones elegidas, evalúa el caso
después de cada respuesta y guarda el mismo documento `objective-morality-case` que usa el resto de la
línea de comandos.

El flujo se llama **Veinte preguntas** porque ese es aproximadamente el tamaño de un caso inicial
pequeño. No es un límite: un caso puede necesitar menos preguntas cuando una respuesta decisiva
resuelve una tradición, y más cuando eliges más tradiciones. Las preguntas provienen de los
contratos, no de un cuestionario escrito aparte, así que no pueden separarse de los motores.

## Instalación

El motor y todos los comandos no interactivos existentes siguen sin dependencias de ejecución. Los
mensajes mejorados son un extra opcional:

```sh
python3 -m pip install 'objective-morality[interactive]'
```

Desde una copia del repositorio, instala el mismo extra en modo editable:

```sh
python3 -m pip install -e ".[interactive]"
```

El extra instala [Questionary](https://github.com/tmbo/questionary) y su biblioteca de soporte de
terminal. Si falta el extra, o si la entrada estándar no es un terminal, el comando recurre
automáticamente a un menú numerado. `--plain` fuerza ese modo.

## Empezar un caso

```sh
morals new --interactive
morals new --interactive -o my_case.json
```

El primer comando pregunta dónde guardar al final. El segundo resuelve el archivo del caso antes de
empezar las preguntas, así una interrupción puede guardar un borrador en lugar de perder las
respuestas.

El flujo pregunta, en orden:

1. **La acción.** Una o dos frases sencillas que describan lo que se está considerando.
2. **Un nombre de caso.** Se usa como etiqueta en el informe y como nombre de archivo predeterminado.
3. **Una o más tradiciones.** Un conjunto inicial con Kant, Utilitarismo, Ross y Ética del cuidado;
   un menú con las veintiocho; o todas.
4. **Las preguntas de premisas.** Generadas por tipo a partir de los contratos.

Para elegir tradiciones en la línea de comandos en lugar de un menú:

```sh
morals new --interactive --engine kantian --engine rossian
```

## Cómo se ve una pregunta

La interfaz mejorada muestra el título de la premisa, una explicación breve, las tradiciones que aún
la necesitan, los valores admisibles y la clave canónica de la premisa. Las opciones con nombre
llevan una descripción breve:

```text
Question: Motive
----------------
The incentive on which the agent acts.

Kantian still needs this premise.
Premise: kantian.motive

? Which one applies?  (Use arrow keys)
   Duty
     Acting from respect for the moral law.
   Inclination
     Acting from sympathy, affection, or another feeling.
   Self-interest
     Acting from prudence or advantage.
   Not sure - choose the possible values
 » Skip for now - leave this premise unknown
   Mark as inapplicable - record a reason
   Explain this question
   ...
```

Una pregunta sin responder empieza en **Skip**, nunca en una respuesta afirmativa ni en un valor
sustantivo. Al corregir una respuesta, se preselecciona la opción actual, el conjunto restringido, la
razón de inaplicabilidad o el mapa. `Explain this question` imprime el significado filosófico más
completo de la premisa y sus valores admisibles. La misma ayuda está disponible en el menú numerado
eligiendo la opción de explicación.

## El ejemplo ejecutable

Este ejemplo completo ejecuta el comando real con respuestas programadas. Usa `--plain` para que la
transcripción sea reproducible sin un terminal. La primera respuesta establece un fallo de deber
perfecto para la regla kantiana, así que las preguntas kantianas restantes no se formulan:

```python
{% include generated/examples/interactive_session.py.txt %}
```

Su salida real:

{% include generated/interactive-session-output.md %}

## Controles tipados

El control proviene del contrato real de la premisa:

| Tipo de premisa | Qué hace el flujo |
| --- | --- |
| Booleana | Sí / No, con el enunciado de la premisa sobre las opciones. |
| Enumerada | Selección única, con una explicación breve para cada miembro. |
| Entera | Un número entero validado; se aplica el dominio del contrato. |
| Texto | Una respuesta de texto libre. |
| Lista de enumerados | Selección múltiple con descripciones. Una lista vacía explícita es una opción aparte. |
| Lista de enteros | Añadir, quitar y vaciar entradas de una en una. Una lista vacía explícita es una opción aparte. |
| Mapa | Editor guiado de clave/valor: elige una clave, elige o escribe su valor, añade o quita entradas. |

El flujo también admite las formas existentes de evaluación restringida e inaplicable cuando el
contrato las permite: un rango de enteros, un conjunto de valores enumerados posibles y una premisa
inaplicable con una razón obligatoria.

**Una colección vacía es una respuesta; una pregunta omitida no lo es.** Si no seleccionas ningún
elemento de una lista, el flujo pregunta si quieres decir «ninguno aplica» (registrar una lista
vacía) o «omitir» (dejar la premisa desconocida). La misma distinción se aplica a los mapas. Una
premisa sin responder nunca se registra como falsa, cero o una colección vacía.

## Preguntas adaptativas

Después de cada respuesta, el flujo vuelve a evaluar los motores seleccionados mediante el
ejecutor normal:

- Una tradición cuyo veredicto ya está establecido no se sigue preguntando. Un juicio parcial
  decisivo termina las preguntas de ese motor aunque sus otras premisas sigan desconocidas.
- Una premisa compartida por varios motores aún indeterminados se pregunta una sola vez.
- Cuando todo el contrato de un motor tiene dominios naturalmente finitos (booleanos o enumerados),
  el análisis existente de adquisición minimax finita propone la siguiente premisa para ese motor.
  Es una ayuda, no una afirmación de optimalidad global para un perfil de varios motores.
- En otro caso, el flujo usa un orden determinista transparente: primero premisas compartidas,
  después booleanas, después dominios enumerados más pequeños, después tipos más amplios o abiertos,
  en orden de contrato.
- Las preguntas omitidas pasan detrás de las demás. Cuando solo quedan preguntas omitidas, el flujo
  lo dice y ofrece evaluar, revisar o volver a una pregunta omitida.

El flujo muestra cuántas premisas has respondido y cuántas tradiciones seleccionadas tienen un
veredicto. No pretende conocer de antemano el número total de preguntas; una respuesta decisiva
puede terminar antes las preguntas de un motor y una revisión puede reabrirlas.

**Determinado no significa completo.** Una tradición está determinada cuando las premisas declaradas
de la regla están respondidas, o cuando un juicio parcial establece su veredicto a partir de un
subconjunto suficiente. Eso no prueba que ningún otro hecho pudiera cambiar el veredicto, ni afirma
optimalidad filosófica. El informe de evaluación mantiene separados los resultados parciales,
indeterminados, restringidos, inaplicables y no determinados.

## Revisar, corregir y terminar

Cada pregunta ofrece **Back**, que vuelve a la pregunta anterior mostrando la respuesta actual. El
menú final ofrece **Review my answers** (revisar mis respuestas), **Revise an answer** (corregir una
respuesta) y, si se omitieron preguntas, **Answer a skipped question** (responder una pregunta
omitida). También puedes elegir **Finish now** (terminar ahora) en cualquier pregunta.

Un caso incompleto es un resultado legítimo. Si ninguna tradición seleccionada tiene veredicto, el
informe sigue mostrando qué premisas están sin resolver; si algunas lo tienen, el informe separa las
tradiciones determinadas de las indeterminadas. Ninguna se trata como un veredicto neutral.

## Guardar y reanudar

En el menú final, **Save the case and report** (guardar el caso y el informe) escribe:

- el documento canónico de caso con claves, que `morals run`, `validate`, `compare`, `sweep` y
  `batch` aceptan sin cambios; y
- opcionalmente, el informe de evaluación en texto, Markdown o JSON.

```sh
morals new --interactive -o my_case.json --report my_case.report.md
morals new --interactive -o my_case.json --report my_case.report.json --report-format json --detail verbose
```

El documento guardado registra la selección de motores en su perfil declarado como
`interactive:<engine-id>,...`; al reanudar el archivo se restaura esa selección:

```sh
morals new --interactive --resume my_case.json
```

Un archivo existente está protegido. Sin `--force`, el flujo pregunta antes de sobrescribir, y puedes
elegir otra ruta o continuar sin borrador. Una ruta recién elegida se comprueba otra vez al guardar;
una interrupción solo escribe en una ruta de salida ya aprobada, y un archivo que apareció después de
empezar la sesión no se sobrescribe en silencio. El documento de caso admite premisas parciales, así
que el borrador puede reanudarse. Un caso público incluido puede abrirse con `--resume`, pero es de
solo lectura: el flujo nunca escribe en el archivo incluido y pide una ruta nueva al guardar. El
flujo nunca escribe en los directorios de casos incluidos en el paquete.

## Usar el caso guardado con los demás comandos

El flujo interactivo no introduce un segundo formato de caso ni un segundo evaluador:

```sh
morals validate my_case.json --engine kantian
morals run my_case.json --engine kantian --detail verbose
morals compare my_case.json my_case_revised.json --engine kantian
morals sweep my_case.json --premise kantian.maxim_fails_conception --values false,true
morals batch my_case.json
```

El caso guardado conserva las claves canónicas de premisas, los identificadores de enumeración y los
valores. Los mensajes y explicaciones son cadenas en inglés en esta versión y están estructurados
para una futura localización; las etiquetas y descripciones filosóficas viven en un único módulo
reutilizable. El caso guardado, en cambio, usa siempre los identificadores canónicos en inglés.

## Límites

- El flujo es una interfaz de terminal. Funciona por SSH y tiene un menú numerado, pero no es una
  aplicación gráfica.
- Las preguntas valen lo que valen las definiciones declaradas de las premisas. No infieren hechos
  del texto de la acción ni llaman a un modelo.
- La ayuda minimax finita solo se aplica cuando todas las premisas del contrato de un motor son
  booleanas o enumeradas. Los contratos con enteros, texto, listas o mapas usan el orden
  determinista.
- El control de selección múltiple registra cada valor elegido una vez, en el orden de declaración
  del enumerado. Si un caso necesita una entrada repetida o un orden concreto, edita el JSON
  guardado; el documento conserva el orden y las repeticiones.
- Una pregunta no es una prueba filosófica. El motor informa la lectura implementada, sus fuentes y
  sus limitaciones; el informe sigue siendo el registro autoritativo.
- Veinte preguntas no pertenece a ninguna de las veintiocho tradiciones. Elegir más tradiciones
  produce más preguntas y más desacuerdo, no un consenso.

Vuelve a la [guía de la CLI]({{ '/es/guides/cli/' | relative_url }}) para los comandos de una sola
ejecución, a la [referencia]({{ '/es/reference/' | relative_url }}) para cada definición de premisa,
o a la [hoja de ruta]({{ '/es/roadmap/' | relative_url }}) para lo que viene después.
