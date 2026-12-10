---
layout: landing
lang: es-419
locale: es_419
title: "Hoja de ruta"
description: "Lo que Objective Morality ya publicó, lo que podría venir después y lo que el proyecto no hará."
permalink: /es/roadmap/
---

# Hoja de ruta

Objective Morality tiene dos objetivos: hacer comprobable la convergencia y la divergencia entre tradiciones éticas, y dar a un proveedor de IA una comprobación determinista con un rastro de auditoría. Esta página describe el estado **posterior a la revisión integral**. Registra lo que ya se publicó, lo que podría venir después y lo que el proyecto deliberadamente no hará. Nombra capacidades, no fechas de publicación ni números de versión.

La lista de tareas del desarrollador vive en [TODO.md](https://github.com/mthomason/ObjectiveMorality/blob/main/TODO.md). Esta página es la versión pública.

## Hecho

| Capacidad | Qué te aporta |
| --- | --- |
| `MoralContext` tipado y dataclasses anidadas | Premisas explícitas y validadas en lugar de diccionarios sueltos |
| Veintiocho motores canónicos | De Kantian y Utilitarian a Epicurean, una implementación por tradición en el orden del perfil público |
| Ida y vuelta a JSON | Guarda un caso, recárgalo y reproduce la comparación |
| CLI de una sola ejecución | `morals` ejecuta `demo`, `run`, `analyze`, `validate`, `new`, `compare`, `sweep`, `batch`, `schema`, `replay`, `engines` y `cases`; sin argumentos imprime la ayuda |
| Autoría de casos | `morals new` escribe una plantilla válida y editable o exporta un caso incluido, con protección contra sobrescritura |
| Análisis comparativo | `morals compare` informa diferencias de premisas, veredictos lado a lado, cambios de veredicto y valor central, notas de consistencia y datos de reproducción |
| Análisis de sensibilidad | `morals sweep` varía una premisa escalar en un rango o valores discretos e informa transiciones de veredicto, rachas estables y el alcance limitado a los valores probados |
| Evaluación por lotes | `morals batch` evalúa una colección de casos e informa distribuciones de veredictos y valores centrales, recuentos de unanimidad y agrupaciones por valor central sin declarar un ganador |
| Contratos con versión | Un JSON Schema para las entradas y un documento JSON de resultado versionado, reutilizables fuera de la CLI |
| Casos incluidos empaquetados | Los 15 archivos de caso se distribuyen en la wheel; `morals run --case NAME` funciona sin una copia del repositorio |
| Datos generados | Tabla del tranvía, datos de la galería, inventarios de enumeraciones, valores y casos, y salida de ejemplo |
| Guía para principiantes | Dos casos resueltos solo en el navegador y luego la ruta de Python tipado |
| Sitio de documentación claro y oscuro | Código y prosa legibles en ambos temas |
| Galería de casos seleccionados | Comparaciones públicas con premisas inspeccionables; `suicide` queda fuera de las superficies públicas |
| Empaquetado | `pip install -e .`, un script de consola `morals` y un extra `dev` |
| Pruebas y CI | pytest, verificaciones de documentos generados y Python 3.11–3.15, con verificación experimental de 3.16 |
| Ingeniería de publicación | Un registro de cambios, una política de versiones anterior a 1.0, un flujo de compilación y verificación, y un procedimiento de publicación para el mantenedor |
| Estado de publicación | Objective Morality 0.8.0 está preparado en este árbol de código para su publicación; esta rama no lo etiqueta ni lo publica. La versión publicada actual es 0.7.0, publicada el 2026-12-09. 0.6.0 es la anterior versión publicada. La [GitHub Release](https://github.com/mthomason/ObjectiveMorality/releases/tag/v0.5.0) inmutable 0.5.0 sigue disponible con procedencia verificada y los mismos digests en TestPyPI y PyPI |
| Guardrail (control de seguridad) y reproducción | Política de autorización, registros de auditoría, revisión del motor y repetición estricta/semántica |
| Contratos de premisas y vistas tipadas | 174 definiciones distintas, 175 vinculaciones en 28 contratos, vistas tipadas y composición de perfiles |
| Evaluaciones y resultados de perfil | Premisas exactas, restringidas, inaplicables y ausentes; decisiones determinadas/indeterminadas; preparación separada de suficiencia |
| Selección de motores | IDs estables, instancias por ejecutor, perfiles seleccionados, comprobaciones de consistencia con alcance y `--engine` en `run`, `validate`, `compare`, `sweep`, `batch` |
| Adaptadores de investigación seleccionados | Documentos versión 2 de comparación, barrido y lote con identidades de contrato, alcance de consistencia, distribuciones seleccionadas y aplicabilidad de concordancia de un solo motor |
| Perfil y repetición de auditoría | Registros versión 2 con perfil seleccionado, repetición estricta/semántica, comprobación de disponibilidad y `--allow-semantic-match` |
| Análisis de suficiencia | La API tipada `analyze_sufficiency` y la CLI `morals analyze` sobre un dominio finito explícito o un fragmento simbólico auditado; evidencia finita, de relevancia, de razones, de adquisición, simbólica y de perfil separada |
| Documento de suficiencia versionado | `"document": "sufficiency"`, esquema `"1"`, campos racionales exactos, alcance explícito de la fuerza de la afirmación y registros honestos de terminación suave/dura |
| Relevancia y explicaciones | Restricciones establecidas frente a completaciones compatibles hipotéticas; conjuntos de contraste y permisivos; relevancia paralela a los ejes con pares de testigos y alcance de fallo |
| Adquisición adaptativa | Minimax sin modelo más costo esperado con prior explícito, manteniendo la probabilidad uno bajo el modelo distinta de la determinación incondicional |
| Maquinaria de prueba simbólica | Un ejecutor de fragmentos auditados con documentos de prueba verificados por repetición y resultados explícitos no admitidos, incompletos y de contraejemplo. Tras las correcciones de 0.8 ningún motor canónico tiene un fragmento auditado, por lo que toda solicitud simbólica devuelve `UNSUPPORTED`; el análisis simbólico general no está disponible |
| Determinación del perfil seleccionado | Dominio finito común, vectores conjuntamente exitosos, estado de completación y alcance explícito de no consenso |
| Benchmarks de libro mayor compartido | Cargas de trabajo de análisis de extremo a extremo medidas, valores predeterminados de recursos acumulativos, mediciones de importación en frío/construcción de documentos y decisión de publicación sobre priors correlacionados |
| Referencia completa | Cada clase, campo, enumeración, regla de motor, campo JSON, script y limitación |
| Documentación localizada | Réplicas de página en inglés, chino simplificado y español con un conmutador de idioma compartido |

## Próximos pasos

La versión 0.6.0 implementó la capa de premisas, evaluaciones, selección, adaptadores y repetición. La versión 0.7.0, publicada el 2026-12-09, implementó la superficie de producto de suficiencia. La versión 0.8.0 preparada completa la base filosófica canónica. El trabajo restante se divide en autoría interactiva de casos para 0.8.1 e integración posterior.

### 0.7 — suficiencia, relevancia y adquisición adaptativa

Publicado en 0.7.0. Estar preparado en la ruta de evaluación 0.6 sigue
significando que las premisas requeridas por los motores seleccionados son exactas; la nueva ruta
`analyze` añade un informe de suficiencia separado. Lee la
[semántica del análisis]({{ '/research/analysis-semantics/' | relative_url }}) (inglés) para el
vocabulario y el [recorrido guiado]({{ '/es/guides/analyze/' | relative_url }}) para ejemplos
ejecutables.

- **Análisis de suficiencia.** Informar qué veredictos determina un conjunto parcial de premisas
  sobre un dominio finito declarado o un fragmento simbólico auditado, qué hojas aún pueden cambiarlos
  y qué evidencia está incompleta o no admitida.
- **Relevancia y explicación.** Informar pares de testigos, irrelevancia demostrada, restricciones
  establecidas, completaciones hipotéticas, cubos que excluyen el contraste y conjuntos permisivos
  sin fusionarlos.
- **Adquisición adaptativa.** Informar la profundidad minimax sin modelo y el costo esperado con
  prior explícito. La probabilidad uno bajo un modelo no es determinación incondicional sobre
  completaciones admisibles.
- **Determinación del perfil seleccionado.** Informar un vector conjuntamente exitoso, o un resultado
  honesto de no determinación o desconocido, nunca una puntuación de consenso ni un veredicto
  agregado.
- **Superficie de producto pública.** La API tipada de Python, `morals analyze`, el documento de
  suficiencia versionado, ejemplos ejecutables, valores de recursos medidos y documentación
  localizada.

0.8.0 está preparado en la rama de desarrollo; no está etiquetado ni publicado. La versión publicada actual sigue siendo 0.7.0 hasta que el mantenedor autorice y complete la publicación.

### 0.8 — mejora filosófica (preparada)

#### Seguimiento de casos y galería

El trabajo de análisis de 0.7 reveló estos problemas de casos y galería; se aplazan deliberadamente
en lugar de cambiarlos en la publicación de análisis:

- Los enlaces de la galería apuntan a archivos de caso mutables en `main`; la galería no registra
  procedencia, valor central ni preparación.
- La prosa estática de la galería puede desviarse de los datos de caso generados.
- El par cook solo difiere en la prosa, y el par del tranvía no es una comparación controlada de una
  sola premisa.
- La antigua heurística de palabras clave de Ethics of Care y su truncamiento en punto
  flotante/orden son comportamiento histórico de 0.7; el motor canónico corregido ya no analiza
  palabras clave ni acumula pesos relacionales en punto flotante.
- La liberación de la promesa se codifica como una conclusión de deber; las relaciones y el impacto
  son listas independientes; faltan premisas epistémicas y de presciencia.
- Las citas por caso siguen aplazadas.

#### Un motor de resolución o de orientación

**Qué requeriría:** una capa de política que combine los veredictos seleccionados en una recomendación, con pesos explícitos, una regla de desacuerdo y un informe de sensibilidad.

**Por qué importa:** el ejecutor actual informa el desacuerdo, pero no decide. Un proveedor todavía tiene que escribir esa política.

#### Lecturas más profundas de las tradiciones de primera pasada

**Qué requeriría:** revisiones de investigación para las veinte tradiciones de primera pasada
comparables a las ocho corregidas, cada una con un tipo de veredicto, una regla documentada, pruebas
y limitaciones públicas actualizadas.

**Por qué importa:** el perfil canónico ya abarca veintiocho tradiciones; lecturas más profundas
hacen que la convergencia y la divergencia sean más informativas sin añadir columnas.

### 0.8.1 — autoría interactiva de casos (siguiente)

El comando actual `morals new` es un generador y exportador de plantillas no interactivo; no hace
preguntas. El siguiente trabajo de desarrollo se titula provisionalmente **Twenty Questions** y
construirá un flujo de autoría interactiva sobre los contratos de premisas, las opciones de
enumeración, la validación, los juicios parciales y la maquinaria de adquisición de información. No
forma parte de 0.8.0 ni está disponible en esta versión.

### Más adelante — integración con agentes y web

#### Un servidor MCP o definición de herramienta

**Qué requeriría:** un pequeño servidor MCP que exponga `run_engines` y `replay_audit` como herramientas, además de un esquema de herramienta y una configuración de agente de ejemplo.

**Por qué importa:** un framework de agentes puede llamar al motor sin una integración personalizada.

#### Un entorno de pruebas web

**Qué requeriría:** una página estática o respaldada por un servidor que edite un `MoralContext`, ejecute el motor y muestre los veredictos y el JSON.

**Por qué importa:** un estudiante puede experimentar sin una instalación local de Python.

### Direcciones de investigación

#### Modelado de incertidumbre probabilística

**Qué requeriría:** un modelo que asigne probabilidades o intervalos de confianza a las premisas e informe cómo se propagan a los veredictos, en lugar del barrido determinista y limitado a los valores probados que ya ofrece `morals sweep`.

**Por qué importa:** convierte «el modelo dice X en estos valores probados» en «el modelo dice X con esta confianza». El análisis de sensibilidad determinista no completa este objetivo de investigación: informa el comportamiento observado bajo premisas controladas, sin ninguna afirmación de probabilidad.

#### Citas por caso

**Qué requeriría:** un campo de cita o un archivo complementario para cada caso, con la fuente filosófica y la justificación del autor.

**Por qué importa:** un estudiante puede rastrear una premisa hasta una lectura en lugar de tratar el caso como un oráculo.

## Más adelante / investigación

- **Estudio empírico de convergencia.** `morals batch` ya proporciona la herramienta de medición: informa recuentos de acuerdo sobre un conjunto seleccionado. La pregunta de investigación —con qué frecuencia coinciden los ocho modelos por dominio y tipo de premisa, y qué significa— sigue abierta.
- **Calibración con expertos.** Pedir a filósofos o instructores de ética que puntúen una muestra y comparar las etiquetas del motor con el panel.
- **Validación intercultural.** Comprobar si las premisas y los vocabularios de veredictos viajan entre tradiciones e idiomas.
- **Informes de explicabilidad.** Producir un relato legible por humanos de qué campos impulsaron cada veredicto, incluidos los pesos y los umbrales.
- **Una ficha del modelo.** Documentar el uso previsto, las limitaciones, los datos de entrenamiento (ninguno) y la evaluación.
- **Una suite de referencia.** Un conjunto estable de casos con veredictos esperados, usada para detectar cambios no intencionados.
- **Localización de enumeraciones en tiempo de ejecución.** El sitio y la guía para estudiantes están traducidos al chino simplificado y al español; las etiquetas de veredicto del motor siguen en inglés para que los casos guardados, el JSON y los registros de auditoría permanezcan estables. Localizar las etiquetas en tiempo de ejecución requeriría un catálogo de etiquetas versionado y pruebas que mantengan intactos los valores públicos.

## No objetivos

- **Un oráculo moral.** El motor no descubre una única respuesta correcta.
- **Reemplazar el juicio humano.** El proveedor es dueño de la política; el revisor es dueño del juicio final.
- **Llamadas ocultas a un LLM.** El motor es determinista y funciona sin conexión.
- **Entrenar con datos de usuarios.** El proyecto no recopila ni entrena con casos aportados por usuarios.

## Cómo proponer trabajo

Abre un issue en [github.com/mthomason/ObjectiveMorality/issues](https://github.com/mthomason/ObjectiveMorality/issues) con el problema, el caso o la integración que afecta y la versión más pequeña que sea útil. Si quieres implementarlo, lee primero [AGENTS.md](https://github.com/mthomason/ObjectiveMorality/blob/main/AGENTS.md) y [Contribuir]({{ '/es/contributing/' | relative_url }}).
