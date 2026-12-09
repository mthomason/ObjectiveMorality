---
layout: landing
lang: es-419
locale: es_419
title: "Empezar con la versión actual"
description: "Instala la última versión publicada, inspecciona los requisitos de los motores, escribe una evaluación mínima y ejecuta comparación, barrido, lote y repetición de auditoría con perfiles seleccionados."
permalink: /es/guides/getting-started/
---

# Empezar con la versión actual

Este recorrido usa la arquitectura 0.6: contratos tipados de premisas, documentos de evaluación,
perfiles seleccionados, decisiones determinadas e indeterminadas, y adaptadores de investigación
seleccionados.

**Aviso de versión.** Esta documentación cubre Objective Morality 0.7.0. La versión 0.6.0 fue la
anterior versión publicada; consulta la página de la versión del proyecto para conocer el estado
actual de publicación. Objective Morality requiere Python 3.11 o posterior. El paquete anterior 0.5.0
sigue disponible con su flujo histórico de caso completo. Si tu índice de paquetes todavía sirve
0.5.0, usa una copia de la etiqueta 0.6.0 o de `main` para este recorrido hasta que se actualice el
índice.

```sh
git clone https://github.com/mthomason/ObjectiveMorality.git
cd ObjectiveMorality
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install -e ".[dev]"
```

En Windows, activa el entorno con `.venv\Scripts\activate`. El motor no tiene dependencias de
ejecución. El extra `dev` añade las herramientas de prueba y documentación.

Salvo que un paso indique otra cosa, ejecuta todos los comandos desde la raíz del repositorio y guarda
allí los archivos JSON de evaluación. Los ejemplos de Python están en `docs/assets/examples/`.

## 1. Descubrir lo disponible

```sh
morals --help
morals engines
morals requirements --engine rawlsian
```

`morals engines` lista identificadores estables, nombres, versiones de contrato, número de premisas,
identificadores de implementación y valores de veredicto. `morals requirements` lee los contratos
seleccionados, no un catálogo escrito a mano. Los inventarios generados en la
[referencia]({{ '/es/reference/' | relative_url }}) muestran todos los motores canónicos y las
definiciones de premisas.

## 2. Empezar con una premisa rawlsiana

Guarda esto como `rawlsian.json`:

```json
{
  "format": "objective-morality-assessment",
  "version": "1",
  "label": "rawlsian_trust",
  "premises": {
    "cooperative_outcome.societal_trust_change": {"value": 1}
  }
}
```

```sh
morals validate rawlsian.json --engine rawlsian
morals run rawlsian.json --engine rawlsian
```

La implementación rawlsiana lee exactamente un entero: un cambio positivo devuelve `Just` y uno
negativo `Unjust`. Es un hecho sobre la regla implementada, no una afirmación de que la tradición
rawlsiana requiera un solo número. El entero es un indicador de confianza, no la justicia misma.

## 3. Añadir una evaluación kantiana de dos premisas

Guarda esto como `kantian.json`:

```json
{
  "format": "objective-morality-assessment",
  "version": "1",
  "label": "kantian_promise",
  "premises": {
    "universalized_result.self_collapse": {"value": false},
    "universalized_result.contradiction_in_will": {"value": false}
  }
}
```

```sh
morals run kantian.json --engine kantian
```

El motor necesita ambas premisas exactas. Devuelve `Permissible` cuando los dos booleanos son false,
e `Impermissible` cuando alguno es true.

## 4. Observar una decisión indeterminada

Elimina la segunda premisa:

```json
{
  "format": "objective-morality-assessment",
  "version": "1",
  "label": "partial_kantian",
  "premises": {
    "universalized_result.self_collapse": {"value": false}
  }
}
```

```sh
morals run partial_kantian.json --engine kantian
morals validate partial_kantian.json --engine kantian
```

El resultado es **indeterminado**, con `universalized_result.contradiction_in_will` como premisa
faltante. Indeterminado no es `NEUTRAL`, no es un error y no es una aprobación automática. El
comando sale con 0 porque una evaluación parcial válida es un resultado válido.

## 5. Seleccionar varias tradiciones

```sh
morals run kantian.json --engine kantian --engine rawlsian
```

El perfil seleccionado ejecuta ambos motores sobre la misma evaluación kantiana de dos premisas.
Kant está determinado mientras Rawls está indeterminado, porque este último necesita
`cooperative_outcome.societal_trust_change`. Usar `partial_kantian.json` aquí dejaría ambos motores
indeterminados. El documento de resultado de perfil registra cada motor
seleccionado, determinado o no, su estado, sus premisas sin resolver y las comprobaciones ejecutadas
o saltadas.

`--engine` se puede repetir o separar con comas. Un caso completo sin `--engine` conserva el
documento de resultado de ocho motores de la versión 1. Una ejecución seleccionada, o cualquier
documento de evaluación, usa la familia versionada de resultado de perfil.

## 6. Estar listo no es suficiencia

Estar listo significa que todas las premisas que lee el motor seleccionado son exactas. **No**
significa que la información baste lógicamente para un veredicto defendible. La información ausente
no es información neutra, y una decisión indeterminada de 0.6 no demuestra que las premisas aportadas
sean filosóficamente insuficientes.

La preparación de 0.7.0 ya ofrece el informe de suficiencia separado: la API tipada
`analyze_sufficiency`, `morals analyze` y el documento de suficiencia versionado. Mantiene separados
el escaneo finito, la relevancia, las razones establecidas e hipotéticas, la adquisición, las pruebas
simbólicas y la determinación del perfil seleccionado. Consulta [Analizar un caso]({{ '/es/guides/analyze/' | relative_url }})
para el recorrido y [Semántica del análisis]({{ '/research/analysis-semantics/' | relative_url }})
(inglés) para el vocabulario.

### Analizar un caso parcial

Con la evaluación kantiana parcial del paso anterior:

```sh
morals analyze partial_kantian.json --engine kantian --reason
```

El informe de texto muestra el dominio finito realmente examinado, el resultado del escaneo, la
relevancia de la hoja restante y cualquier familia de razones. Una afirmación finita es exacta solo
para ese dominio declarado. Usa `-f json` para el documento de suficiencia versionado completo.

## 7. Ejecutar el flujo de Python

El ejemplo ejecutable completo usa las mismas llamadas de biblioteca que la CLI:

```python
{% include generated/examples/getting_started.py.txt %}
```

Ejecuta:

```sh
python3 docs/assets/examples/getting_started.py
```

Resultado esperado:

{% include generated/getting-started-output.md %}

## 8. Comparar, barrer y procesar por lote

Los adaptadores seleccionados aceptan `engine_ids` en Python y `--engine` en la línea de comandos:

```sh
morals compare --case trolley_switch --case trolley_fat_man --engine kantian,rawlsian
morals sweep --case trolley_switch --premise consequences.net_utility --values=-5,0,5 --engine utilitarian
morals batch --case trolley_switch --case tell_a_lie --engine kantian
```

- La comparación seleccionada evalúa ambos lados con el mismo perfil y registra los contratos
  seleccionados y el alcance de consistencia de cada lado.
- El barrido seleccionado compone el perfil una vez, evalúa cada punto y siempre evalúa la premisa
  barrida explícita.
- El lote seleccionado usa solo los motores seleccionados. Un perfil de un solo motor marca la
  concordancia entre tradiciones como no aplicable, en lugar de informar una unanimidad trivial.

Ejemplo completo de Python:

```python
{% include generated/examples/research_adapters.py.txt %}
```

Ejecuta:

```sh
python3 docs/assets/examples/research_adapters.py
```

Resultado esperado:

{% include generated/research-adapters-output.md %}

## 9. Reproducir un registro de auditoría histórico

El registro de auditoría publicado con v0.5.0 se conserva sin cambios en los ejemplos. Es un
registro histórico real, no uno sintetizado con el código actual.

```python
{% include generated/examples/audit_replay.py.txt %}
```

Ejecuta:

```sh
python3 docs/assets/examples/audit_replay.py
```

Resultado esperado:

{% include generated/audit-replay-output.md %}

Los veredictos y la decisión se reproducen, pero la revisión del código registrada difiere del árbol
actual. Por eso la repetición estricta sale con 1. La opción explícita acepta la coincidencia
semántica e imprime una advertencia:

```sh
morals replay docs/assets/examples/report_audit_v0.5.0.json
morals replay docs/assets/examples/report_audit_v0.5.0.json --allow-semantic-match
```

Una coincidencia semántica afirma que los veredictos, la decisión, el perfil y la política se
reproducen. No autentica el registro ni reproduce la compilación original.

## 10. Siguientes pasos

- [Contratos de premisas y evaluaciones]({{ '/design/premise-contracts/' | relative_url }}) (inglés).
- [Usar la línea de comandos]({{ '/es/guides/cli/' | relative_url }}).
- [Agregar un framework]({{ '/es/guides/add-a-framework/' | relative_url }}).
- [Analizar un caso]({{ '/es/guides/analyze/' | relative_url }}) para informes de suficiencia,
  dominios explícitos, modelos de adquisición, pruebas simbólicas y agotamiento de recursos.
- [Suficiencia de premisas]({{ '/research/premise-sufficiency/' | relative_url }}) (inglés) para lo
  que establecen los resultados de la investigación y lo que sigue abierto.
