---
layout: landing
lang: es-419
locale: es_419
title: "Hoja de ruta"
description: "Lo que Objective Morality ha entregado, lo que podría venir después y lo que el proyecto no hará."
permalink: /es/roadmap/
---

# Hoja de ruta

Objective Morality tiene dos objetivos: hacer comprobables la convergencia y el desacuerdo entre tradiciones éticas, y dar a un proveedor de IA una comprobación determinista con un rastro de auditoría. Esta página describe el estado **posterior a la renovación**. Registra lo que se ha entregado, lo que podría venir después y lo que el proyecto deliberadamente no hará. Nombra capacidades, no fechas de publicación ni números de versión.

La lista de tareas para desarrolladores está en [TODO.md](https://github.com/mthomason/ObjectiveMorality/blob/main/TODO.md). Esta página es la versión pública.

## Hecho

| Capacidad | Qué te da |
| --- | --- |
| Documentos de caso con premisas por clave | Valores exactos, restricciones, razones de inaplicabilidad y premisas ausentes-como-desconocidas |
| Modelo heredado de caso completo | `MoralContext` tipado y dataclasses anidadas, conservados por compatibilidad y registros históricos |
| Veintiocho motores canónicos | Una implementación por tradición, de Kantian y Utilitarian a Epicurean, con un inventario de identidades generado |
| Ida y vuelta JSON | Guarda un caso, recárgalo y reproduce la comparación |
| CLI de una sola ejecución | `morals` ejecuta `demo`, `run`, `analyze`, `validate`, `new`, `compare`, `sweep`, `batch`, `schema`, `replay`, `engines` y `cases`; sin argumentos imprime la ayuda |
| Autoría de casos | `morals new` escribe una plantilla válida y editable o exporta un caso incluido, con protección contra sobrescritura |
| Análisis comparativo | `morals compare` informa diferencias de premisas, veredictos lado a lado, cambios de veredicto y valor central, notas de consistencia y datos de reproducción |
| Análisis de sensibilidad | `morals sweep` varía una premisa escalar en un rango o valores discretos e informa transiciones de veredicto, tramos estables y el alcance de solo valores probados |
| Evaluación por lotes | `morals batch` evalúa una colección de casos e informa distribuciones de veredicto y núcleo, recuentos de unanimidad y agrupaciones centrales sin declarar un ganador |
| Contratos versionados | Un JSON Schema para entradas y un documento JSON de resultado versionado, reutilizables fuera de la CLI |
| Casos incluidos empaquetados | Los 15 archivos de caso viajan en el wheel; `morals run --case NAME` funciona sin un clon |
| Datos generados | Tabla del tranvía, datos de la galería, inventarios de enums/valores/casos y salida de ejemplos |
| Guía para principiantes | Dos casos resueltos, un documento de caso con claves y la ruta de línea de comandos |
| Sitio de documentación claro/oscuro | Código y prosa legibles en ambos temas |
| Galería de casos curada | Comparaciones públicas con premisas inspeccionables; `suicide` queda fuera de las superficies públicas |
| Empaquetado | Instalación por PyPI y Homebrew, `pip install -e .`, un script de consola `morals` y un extra `dev` |
| Pruebas y CI | pytest, comprobaciones de documentos generados y Python 3.11–3.15, con 3.16 experimental |
| Ingeniería de publicación | Un changelog, una política de versiones pre-1.0, un flujo de construcción y verificación, y un procedimiento de publicación para el mantenedor |
| Estado de publicación | Objective Morality 0.9.1 se publicó el 2026-12-11 como una [GitHub Release](https://github.com/mthomason/ObjectiveMorality/releases/tag/v0.9.1) inmutable, en TestPyPI y en PyPI, con una fórmula de Homebrew verificada en `mthomason/tap` que incluye el extra interactivo. Las versiones 0.9.0, 0.8.1, 0.8.0, 0.7.0 y 0.6.0 siguen disponibles; la versión inmutable 0.5.0 conserva su compatibilidad histórica con Python 3.9. Objective Morality 0.10.0 y `objective-morality-mcp` 0.1.0 están preparados para publicación, pero aún no se han publicado |
| Barrera y reproducción | Política de autorización, registros de auditoría, revisión del motor y reproducción estricta/semántica |
| Contratos de premisa y vistas tipadas | 175 definiciones de premisa distintas en 176 vinculaciones dentro de 28 contratos de motor, vistas de premisa tipadas y composición de perfil |
| Documentos de caso e informes con claves | `objective-morality-case` versión 1, la galería de documentos incluidos con claves, el documento `evaluation-report` texto/Markdown/JSON y los adaptadores de comparación/barrido/lote con claves |
| Registros de auditoría con claves | Registros de versión 4 que almacenan el caso con claves, el perfil seleccionado, los estados y la identidad de explicación, y reevalúan en lugar de solo reproducir |
| Ocho motores corregidos | Kantian, Utilitarian, Aristotelian, Contractualist, Rossian, Nietzschean, Ethics of Care y Rawlsian implementan ahora las lecturas de investigación 0.8 |
| Evaluaciones y resultados de perfil | Documentos de evaluación con premisas exactas, restringidas, inaplicables y ausentes; decisiones determinadas e indeterminadas; preparación distinta de suficiencia |
| Selección de motores | ID de motor estables, instancias por ejecutor, perfiles seleccionados, comprobaciones de consistencia con alcance y `--engine` en `run`, `validate`, `compare`, `sweep` y `batch` |
| Adaptadores de investigación seleccionados | Documentos de comparación, barrido y lote de versión 2 con identidades de contrato, alcance de consistencia por lado o de barrido, distribuciones de motores seleccionados y aplicabilidad de concordancia de un solo motor |
| Perfil de auditoría y reproducción | Registros de auditoría de perfil seleccionado de versión 2, reproducción estricta frente a semántica, comprobaciones de disponibilidad de implementación y `--allow-semantic-match` |
| Análisis de suficiencia | API tipada `analyze_sufficiency` y CLI `morals analyze` sobre un dominio finito explícito o un fragmento simbólico auditado; evidencia finita, de relevancia, de razones, de adquisición, simbólica y de perfil separadas |
| Documento de suficiencia versionado | `"document": "sufficiency"`, esquema `"1"`, campos racionales exactos, alcance explícito de fuerza de la afirmación y registros honestos de terminación suave/dura |
| Relevancia y explicaciones | Restricciones establecidas frente a completaciones compatibles hipotéticas; láminas y conjuntos permisivos; relevancia paralela a los ejes con pares testigo y alcance de fallo |
| Adquisición adaptativa | Minimax sin modelo más costo esperado con prior explícito, manteniendo la probabilidad uno bajo el modelo distinta de la determinación incondicional |
| Maquinaria de prueba simbólica | Un ejecutor de fragmento auditado con documentos de prueba verificados por reproducción y resultados explícitos no admitidos, incompletos y de contraejemplo. Tras las correcciones 0.8 ningún motor canónico tiene un fragmento auditado, así que toda solicitud simbólica devuelve `UNSUPPORTED`; el análisis simbólico general no está disponible |
| Determinación de perfil seleccionado | Dominio finito común, vectores conjuntamente exitosos, estado de completación y alcance explícito sin consenso |
| Benchmarks de libro mayor compartido | Cargas de trabajo de análisis de extremo a extremo medidas, valores predeterminados de recursos acumulativos, mediciones de importación en frío/construcción de documentos y una decisión de publicación de prior correlacionado |
| Referencia completa | Cada clase, campo, enum, regla de motor, campo JSON, script y limitación |
| Documentación localizada | Espejos en inglés, chino simplificado y español del recorrido principal, con un conmutador de idioma compartido; las páginas académicas detalladas siguen en inglés con resúmenes traducidos |

## Próximos pasos

La versión 0.6.0 implementó la capa de premisas, evaluación, selección, adaptadores y reproducción. La versión 0.7.0, publicada el 2026-12-09, implementó la superficie de producto de suficiencia. La versión 0.8.0, publicada el 2026-12-10, completa la base filosófica canónica. La versión 0.8.1, publicada el 2026-12-10, añade la autoría interactiva de casos. La versión 0.9.0, publicada el 2026-12-11, unifica la selección de casos, separa la determinación computacional del juicio moral y hace más concisa la salida humana predeterminada. La versión 0.9.1, publicada el 2026-12-11, es una corrección de mantenimiento de nivel parche de los diagnósticos de validación, la protección de escritura y la presentación de base parcial. La preparación de la versión 0.10.0 añade ayudantes públicos de creación guiada y un servidor MCP local de solo lectura con integraciones para Claude Code, OpenAI Codex y VS Code. Todavía no existe una etiqueta, paquete, fórmula de Homebrew ni entrada del registro de 0.10.0; la integración web sigue siendo trabajo posterior.

### 0.7 — suficiencia, relevancia y adquisición adaptativa

Publicado en 0.7.0. La preparación en la ruta de evaluación 0.6 sigue significando que las premisas requeridas por los motores seleccionados son exactas; la nueva ruta `analyze` añade un informe de suficiencia separado. Lee la [semántica del análisis]({{ '/research/analysis-semantics/' | relative_url }}) para el vocabulario y el [recorrido guiado]({{ '/es/guides/analyze/' | relative_url }}) para ejemplos ejecutables.

- **Análisis de suficiencia.** Informa qué veredictos determina un conjunto parcial de premisas sobre un dominio finito declarado o un fragmento simbólico auditado, qué hojas aún pueden cambiarlos y qué evidencia está incompleta o no admitida.
- **Relevancia y explicación.** Informa pares testigo, irrelevancia probada, restricciones establecidas, completaciones hipotéticas, cubos que excluyen láminas y conjuntos permisivos sin fusionarlos.
- **Adquisición adaptativa.** Informa profundidad minimax sin modelo y costo esperado con prior explícito. La probabilidad uno bajo un modelo no es determinación incondicional sobre completaciones admisibles.
- **Determinación de perfil seleccionado.** Informa un vector conjuntamente exitoso, o un resultado honesto de no determinación o desconocido, nunca una puntuación de consenso ni un veredicto agregado.
- **Superficie de producto pública.** La API tipada de Python, `morals analyze`, el documento de suficiencia versionado, ejemplos ejecutables, valores predeterminados de recursos medidos y documentación localizada.

0.8.0 se publicó el 2026-12-10.

### 0.8 — mejora filosófica (publicada)

#### Seguimiento de casos y galería

El trabajo de análisis 0.7 sacó a la luz estos problemas de casos y galería; se aplazan deliberadamente en lugar de cambiarlos en la versión de análisis:

- La galería es ahora un registro histórico de la era 0.7 incluido en el repositorio, de las reglas retiradas de ocho motores. No se regenera y no es una reevaluación bajo 0.8. La galería actual es el conjunto de documentos incluidos con claves.
- El par de cocineros difiere solo en la prosa. Sus veredictos 0.7 son históricos, y un caso actual con claves necesitaría premisas explícitas para cada motor.
- El ejercicio de la promesa 0.8 se codifica como listas de deberes más grados ordinales; las relaciones y los impactos siguen siendo listas independientes, y las premisas epistémicas y de conocimiento previo aún faltan.
- El motor corregido de ética del cuidado ya no analiza palabras clave ni acumula pesos de relación de punto flotante en el orden de la lista. `EthicsOfCareEngineBasic`, no registrado, conserva el antiguo comportamiento de solo etiqueta para la API publicada.
- Los documentos con claves admiten metadatos de cita por premisa; las citas se registran, no se verifican.

#### Un motor de resolución u orientación

**Qué haría falta:** una capa de política que combine los veredictos canónicos seleccionados en una recomendación, con pesos explícitos, una regla de desacuerdo y un informe de sensibilidad.

**Por qué importa:** el ejecutor actual informa el desacuerdo pero no decide. El proveedor todavía tiene que escribir esa política.

#### Lecturas más profundas de las tradiciones de primera pasada

**Qué haría falta:** revisiones de investigación para los veinte motores de primera pasada comparables a los ocho corregidos, cada una con un tipo de veredicto, una regla documentada, pruebas y limitaciones públicas actualizadas.

**Por qué importa:** el perfil canónico ya abarca veintiocho tradiciones; lecturas más profundas hacen más informativa la convergencia y la divergencia sin añadir columnas.

### 0.8.1 — Veinte preguntas (publicado)

La versión 0.8.1 se publicó el 2026-12-10. Añade **Twenty Questions (Veinte preguntas)**, un flujo de
autoría interactivo sobre los contratos de premisa, las opciones de enumeración, la validación, los
juicios parciales y la maquinaria de adquisición finita existentes. La [GitHub Release](https://github.com/mthomason/ObjectiveMorality/releases/tag/v0.8.1)
registra los artefactos inmutables, y el [registro de cambios](https://github.com/mthomason/ObjectiveMorality/blob/main/CHANGELOG.md)
registra los resúmenes y las ejecuciones de los flujos.

- `morals new --interactive` pregunta por la acción, un nombre de caso y una o más tradiciones, y
  genera preguntas tipadas a partir de los contratos de premisa de los motores elegidos.
- Los controles booleanos, enumerados, enteros, de texto, de lista y de mapa llevan explicaciones
  breves; las respuestas de omisión, inaplicable, rango de enteros y conjunto de enumerados siguen
  siendo distintas.
- Los motores elegidos se vuelven a evaluar después de cada respuesta, así que un motor determinado
  sale del conjunto. El análisis minimax finito propone una siguiente premisa para contratos
  totalmente finitos; el resto usa un orden determinista.
- Las respuestas se pueden revisar, corregir y omitir; un caso incompleto se puede evaluar y guardar.
- El artefacto guardado es el documento canónico de caso con claves. `--resume` lo continúa y
  `--report` escribe texto, Markdown o JSON.
- La experiencia mejorada es el extra opcional `objective-morality[interactive]`; el motor y todos
  los comandos de una sola ejecución siguen sin dependencias, y hay un menú numerado de respaldo sin
  Questionary ni terminal.

La versión se numera 0.8.1 por decisión del mantenedor aunque la convención anterior a 1.0 contaría
una función aditiva como versión MINOR. Esa decisión se aplica solo a esta versión; la política
general de [RELEASING.md](https://github.com/mthomason/ObjectiveMorality/blob/main/RELEASING.md) no
cambia.

### 0.9.1 — Review Corrections (publicada)

La versión 0.9.1 se publicó el 2026-12-11. Es una corrección de mantenimiento de nivel parche: la validación de evaluaciones informa cada defecto independiente, las escrituras fallan de forma segura cuando no se puede establecer la identidad de un archivo, y los resúmenes concisos etiquetan los juicios autoritativos de base parcial. No cambió ninguna regla filosófica, definición de premisa, veredicto canónico, selección de casos ni esquema de documento. La [GitHub Release](https://github.com/mthomason/ObjectiveMorality/releases/tag/v0.9.1) registra los artefactos inmutables.

- Los diagnósticos de evaluación combinan errores de esquema y de restricción; un rango no construible ya no queda oculto tras un error no relacionado.
- Las escrituras no interactivas e interactivas se rechazan cuando la identidad de la ruta es desconocida, incluidos enlaces simbólicos circulares, enlaces duros y alias de casos del paquete.
- Los resúmenes de texto y Markdown anotan `[partial basis]` una vez, usando el campo autoritativo `partial_basis`.

### 0.9.0 — The Human Condition (publicada)

La versión 0.9.0 se publicó el 2026-12-11. Hace de `--case` el único selector de casos incluidos,
retira del wheel el inventario antiguo de casos completos y conserva la entrada archivada y la
repetición, separa la determinación computacional del juicio filosófico y hace concisa y adaptable
al ancho la salida humana predeterminada. La [GitHub Release](https://github.com/mthomason/ObjectiveMorality/releases/tag/v0.9.0)
registra los artefactos inmutables.

- `run`, `analyze`, `validate`, `new`, `compare`, `sweep` y `batch` comparten el catálogo público
  de casos con claves; `--document-case` sigue siendo un alias obsoleto.
- Salida de resumen por defecto (`--detail summary|standard|verbose`) y una `demo` que compara los
  casos del cambio de aguja y del puente lado a lado.
- `analyze` distingue la determinación computacional de un juicio moral determinado, y
  `--require-determined` es coherente en `run`, `analyze` y `batch`.
- `analyze --reason` y `--foil` muestran sus resultados principales en el resumen
  predeterminado, y `requirements --engine` enumera las claves y los tipos de premisa del motor
  seleccionado.
- El documento de suficiencia es schema `"2"`; `satisfied` es la puerta filosófica y
  `computational_satisfied` conserva el significado computacional anterior.

### Preparación de versión — integración local con agentes

#### Un servidor MCP local y habilidades para agentes

**Preparado para publicación en 0.10.0; aún no publicado.** El paquete `objective-morality-mcp`, versionado por
separado en `integrations/mcp/`, expone cuatro herramientas stdio de solo lectura: `om_catalog`,
`om_evaluate`, `om_compare` y `om_next_question`. Reutiliza el runner público y el informe de
evaluación, nunca promedia veredictos y no necesita cuenta, clave de API, telemetría ni puerto de
escucha. Los manifiestos de Claude Code, OpenAI Codex y VS Code y las habilidades compartidas
`demo`, `interview` y `what-if` se generan desde una sola especificación de lanzamiento. Consulta la
[guía para agentes]({{ '/es/agents/' | relative_url }}).

La publicación está pendiente de la versión 0.10.0 del motor. La rueda del servidor y los metadatos
del registro MCP están preparados para una versión separada `mcp-v0.1.0`; PyPI, la entrada del
registro y la fórmula de Homebrew aún no se han publicado.

### Más adelante — integración web

#### Un patio de juegos web

**Qué haría falta:** una página estática o respaldada por servidor que edite una evaluación, ejecute los motores seleccionados y muestre los veredictos, el resultado de perfil y el JSON.

**Por qué importa:** un estudiante puede experimentar sin una instalación local de Python.

### Direcciones de investigación

#### Modelado de incertidumbre probabilística

**Qué haría falta:** un modelo que asigne probabilidades o intervalos de confianza a las premisas e informe cómo se propagan a los veredictos, en lugar del barrido determinista de solo valores probados que ya ofrece `morals sweep`.

**Por qué importa:** convierte "el modelo dice X en estos valores probados" en "el modelo dice X con esta confianza". El análisis de sensibilidad determinista no completa este objetivo de investigación: informa el comportamiento observado bajo premisas controladas, sin afirmación de probabilidad.

#### Citas por caso

**Qué haría falta:** un campo de cita o archivo complementario para cada caso, con la fuente filosófica y la justificación del autor.

**Por qué importa:** un estudiante puede rastrear una premisa hasta una lectura en lugar de tratar el caso como un oráculo.

## Más adelante / investigación

- **Estudio empírico de convergencia.** `morals batch` ya proporciona la herramienta de medición: informa recuentos de concordancia conscientes del estado sobre un conjunto curado sin agrupar casos no relacionados. La pregunta de investigación —con qué frecuencia coinciden los veintiocho modelos por dominio y tipo de premisa, y qué significa— sigue abierta.
- **Calibración experta.** Pide a filósofos o instructores de ética que puntúen una muestra y comparen las etiquetas del motor con el panel.
- **Validación intercultural.** Comprueba si las premisas y los vocabularios de veredicto viajan entre tradiciones e idiomas.
- **Informes de explicabilidad.** Produce una explicación legible por humanos de qué premisas y ramas de reglas impulsaron cada veredicto.
- **Una tarjeta de modelo.** Documenta el uso previsto, las limitaciones, los datos de entrenamiento (ninguno) y la evaluación.
- **Una suite de benchmarks.** Un conjunto estable de casos con veredictos esperados, usado para detectar cambios no intencionados.
- **Localización de enums en tiempo de ejecución.** El sitio y la guía para estudiantes están traducidos al chino simplificado y al español; las etiquetas de veredicto del motor siguen en inglés para que los casos guardados, el JSON y los registros de auditoría permanezcan estables. Localizar las etiquetas en tiempo de ejecución requeriría un catálogo de etiquetas versionado y pruebas que mantengan los valores públicos sin cambios.

## No objetivos

- **Un oráculo moral.** El motor no descubre una única respuesta correcta.
- **Reemplazar el juicio humano.** El proveedor posee la política; el revisor posee el juicio final.
- **Llamadas ocultas a LLM.** El motor es determinista y sin conexión.
- **Entrenamiento con datos de usuarios.** El proyecto no recopila ni entrena con casos aportados por usuarios.

## Cómo proponer trabajo

Abre un issue en [github.com/mthomason/ObjectiveMorality/issues](https://github.com/mthomason/ObjectiveMorality/issues) con el problema, el caso o la integración que afecta, y la versión mínima útil. Si quieres implementarlo, lee primero [AGENTS.md](https://github.com/mthomason/ObjectiveMorality/blob/main/AGENTS.md) y [Contribuir]({{ '/es/contributing/' | relative_url }}).
