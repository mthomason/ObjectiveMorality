---
layout: landing
lang: es-419
locale: es_419
title: "Investigación"
description: "Los fundamentos intelectuales de Objective Morality: qué codifican los motores canónicos, cómo se relacionan con la literatura filosófica, qué han hecho otros proyectos de ética computacional y dónde nuestra interpretación es incierta o errónea."
permalink: /es/research/
---

# Investigación

> **Actualización 0.8 (2026-12-10).** El perfil canónico ahora evalúa **28 motores**: los ocho
> originales, corregidos a partir de la literatura primaria, y veinte tradiciones de expansión con sus
> propias lecturas declaradas, fuentes, limitaciones y etiquetas de madurez. Las páginas siguientes son
> el **registro de investigación de la era 0.7** para los ocho originales; se conservan como historia,
> no como inventario actual. Páginas actuales de 0.8: [investigación por tradición]({{ '/research/traditions/' | relative_url }}),
> [reconstrucción de casos]({{ '/research/case-reconstruction/' | relative_url }}),
> [biblioteca de casos 0.8]({{ '/research/case-library/' | relative_url }}), [madurez]({{ '/maturity/' | relative_url }}) y la
> [metodología]({{ '/research/methodology/' | relative_url }}). La investigación, implementación y crítica asistidas por IA en
> tres pasadas se divulgan allí; no son revisión académica por pares.

Esta página es el resumen en español del índice de investigación. Las páginas académicas detalladas
enlazadas abajo están actualmente en inglés y marcadas como `untranslated`; este resumen coincide con
su interpretación actual.

Objective Morality devuelve ocho veredictos de ocho tradiciones éticas en el registro 0.7. El motor es
un programa Python determinista con una API pública y un rastro de auditoría, pero la pregunta
interesante nunca fue *si se ejecuta*, sino *si lo que calcula significa algo*.

Esta área de investigación es donde planteamos esa pregunta con honestidad. Es **investigación, no
justificación**. No suponemos que los ocho motores representen fielmente las tradiciones cuyos nombres
llevan. Leemos la literatura primaria, comparamos nuestras implementaciones con ella, examinamos lo que
otros investigadores han construido y registramos con claridad dónde somos fieles, dónde elegimos una
interpretación entre varias y dónde simplemente nos equivocamos.

## Por qué existe

Un motor ético determinista es tentador para exagerar. Es fácil decir que el motor kantiano *es* Kant,
o que coincidir con un punto de referencia *es* corrección moral. Ninguna de las dos cosas es cierta.
El propósito de este trabajo es hacer que la brecha entre nuestro software y la filosofía en la que se
basa sea pequeña, visible y honesta, para que un estudiante, un docente o un proveedor de IA pueda ver
exactamente en qué se apoya.

## Alcance y no objetivos

**Dentro del alcance:**

- El contenido filosófico de cada uno de los ocho motores, verificado contra la literatura.
- La relación entre nuestras implementaciones y los textos filosóficos originales.
- El trabajo previo en ética computacional: qué han construido y demostrado otros.
- Cómo puede evaluarse de forma significativa y reproducible la filosofía moral computacional.
- Un registro de deficiencias, simplificaciones y oportunidades de investigación.

**Fuera del alcance (por ahora):**

- Cambiar el algoritmo de cualquier motor. Primero es investigación; los cambios de implementación
  vienen después, como trabajo separado y revisado.
- Demostrar el nombre del proyecto. No suponemos una conclusión metaética; las auditorías de
  tradiciones tocan el realismo y el antirrealismo solo donde una tradición lo exige.
- Una afirmación de verdad moral. El motor compara; no decide, y estas notas tampoco.

## Orden de lectura

1. [Bibliografía]({{ '/research/bibliography/' | relative_url }}) — las fuentes que inspeccionamos, con identificadores
   precisos y las revisiones de cada repositorio externo que examinamos.
2. [Trabajo previo]({{ '/research/prior-art/' | relative_url }}) — los proyectos de ética computacional que estudiamos y lo
   que cada uno demuestra realmente.
3. [Tradiciones]({{ '/research/traditions/' | relative_url }}) — una auditoría por motor: afirmaciones respaldadas por la
   literatura, interpretaciones reconocidas, nuestra lectura particular, conveniencias de ingeniería,
   supuestos no respaldados, limitaciones y contraejemplos conocidos, y preguntas abiertas.
4. [Experimentos de los motores]({{ '/research/experiments/' | relative_url }}) — pruebas reproducibles de comportamientos
   cuestionables, con entradas, comandos, salidas y la revisión del motor.
5. [Reproduce los experimentos]({{ '/research/reproduce/' | relative_url }}) — ejecuta las pruebas públicas con 0.7.0.
6. [Suficiencia de premisas]({{ '/research/premise-sufficiency/' | relative_url }}) — qué premisas necesita cada motor,
   cuándo un conjunto parcial determina un veredicto y por qué la suficiencia computacional no es
   suficiencia filosófica.
7. [Semántica del análisis]({{ '/research/analysis-semantics/' | relative_url }}) — cómo leer el informe de suficiencia:
   veredicto frente a glosa, declarado frente a relevante, establecido frente a compatible, finito
   frente a simbólico, condicional frente a incondicional, contraejemplo frente a incompleto, y perfil
   frente a consenso.
8. [Agentes y MCP]({{ '/research/agents-mcp/' | relative_url }}) — cómo un agente podría usar el motor sin conocer su
   implementación.
9. [Metodología]({{ '/research/methodology/' | relative_url }}) — cómo planeamos evaluar el motor científicamente y por qué
   la corrección del software no es lo mismo que la adecuación filosófica.
10. [Limitaciones]({{ '/research/limitations/' | relative_url }}) — el registro priorizado de lo que encontramos mal o
    faltante, y qué hacer al respecto.
11. [Próximos pasos]({{ '/research/next-steps/' | relative_url }}) — solicitudes priorizadas de fuentes y herramientas, y
    preguntas abiertas.

## Estado y punto de control

Este trabajo está en curso; este punto de control registra su estado actual para que una sesión futura
pueda retomarlo. En estas páginas, **establecido** significa una afirmación que se sigue de la fuente
inspeccionada, un contrato de código o una observación reproducida; **preliminar** significa un juicio
interpretativo que pasó por la revisión crítica de IA, que no es revisión académica por pares.

- **Bibliografía** — escrita. Se registran el estado de inspección, las revisiones verificadas de los
  repositorios y las lagunas conocidas de la biblioteca. *Completa para esta pasada.*
- **Trabajo previo** — los ocho repositorios externos analizados, con SHA fijados, licencias y la
  distinción entre demostrado y afirmado. *Completo para esta pasada.*
- **Tradiciones** — los ocho motores auditados contra los textos primarios disponibles, el SEP y el
  código; la auditoría de ética del cuidado se basa en Noddings 2012, con Gilligan, Held y Tronto
  ausentes. *Completa para esta pasada.*
- **Experimentos de los motores** — se registran pruebas de truncamiento, discontinuidad, premisas
  proxy y el mapeo central amo/esclavo contra la revisión `46bc6bff…`. *Comportamiento observado
  establecido; significado preliminar (revisado por IA, no por pares).*
- **Reproduce los experimentos** — pruebas públicas en `docs/assets/examples/`, ejecutadas por
  `generate_docs` y probadas. *Completa para esta pasada.*
- **Suficiencia de premisas** — dependencias de los motores, conjuntos mínimos suficientes, la
  distinción computacional-filosófica, una prueba pública, verificaciones cruzadas de Z3 acotadas y no
  acotadas, y la capa de representación de 0.6. El informe de suficiencia separado se publicó en 0.7.0.
  *Pasada de investigación completa; estado de implementación actualizado para la versión 0.7.*
- **Agentes y MCP** — un esbozo de investigación del flujo de adquisición y la separación de
  responsabilidades. *Completo para esta pasada.*
- **Metodología** — escrita. *Completa para esta pasada.*
- **Limitaciones** — el registro priorizado está escrito. *Completo para esta pasada.*
- **Próximos pasos** — solicitudes priorizadas de fuentes y herramientas. *Completas para esta pasada.*
- **Expansión de la biblioteca (2026-12-07)** — una pasada de adquisición acotada añadió ediciones y
  textos primarios verificados para las tradiciones existentes, las tradiciones prospectivas y la
  investigación computacional, además del archivo ETHICS y 37 nuevas entradas de orientación del SEP.
  La [bibliografía]({{ '/research/bibliography/' | relative_url }}) registra el estado, la licencia y lo que sigue siendo solo
  comprable de cada elemento. *Completa para esta pasada; ningún hallazgo de motor cambió.*

### Estado de la revisión

Una pasada de revisión crítica de IA verificó las citas contra las fuentes primarias, volvió a ejecutar
las pruebas y cuestionó las afirmaciones del trabajo previo; las correcciones de cada ronda se registran
en los commits de la rama. Esto **no es revisión académica por pares**. Los hallazgos marcados como
**preliminares** siguen siendo el juicio de este trabajo, no un consenso académico. El
[registro de limitaciones]({{ '/research/limitations/' | relative_url }}) separa lo que está resuelto a nivel de código de lo
que es interpretativo.

### Preguntas pendientes

La mayoría de las auditorías de tradiciones terminan con preguntas abiertas; las de mayor valor son:

- ¿Cuáles de los ocho motores se describen de forma defendible con el nombre de la tradición, y cuáles
  deberían reetiquetarse como heurísticas hasta que exista un modelo más fiel?
- ¿Debería la escala compartida `GOOD`/`BAD`/`NEUTRAL` separar "permitido" de "bueno"?
- ¿Puede corregirse el truncamiento del cuidado sin cambiar ningún veredicto registrado, y el umbral
  rossiano y el respaldo utilitarista son defectos o decisiones de diseño?
- ¿Qué capacidades faltantes (máximas, distribuciones, estructura causal, credencias) valen el costo de
  representación, y en qué orden?
- ¿Qué comparaciones entre tradiciones siguen siendo filosóficamente significativas para un subconjunto
  de motores seleccionado, ahora que 0.6 ejecuta perfiles con comprobaciones delimitadas y razones de
  omisión registradas?
- ¿Qué preguntas de suficiencia, relevancia y adquisición adaptativa siguen abiertas después del
  informe finito, de modelo explícito y simbólico auditado de 0.7, sin cambiar las ocho reglas
  filosóficas?

---

La biblioteca de investigación vive fuera de este repositorio en `~/Projects/OMResearch/` y se mantiene
separada del paquete distribuible. No se copia ningún texto de terceros en este proyecto; citamos y
señalamos, no reproducimos.
