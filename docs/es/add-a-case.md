---
layout: landing
lang: es-419
locale: es_419
title: "Agregar un caso"
description: "Agrega un caso mínimo, un caso completamente especificado y un caso solo JSON a Objective Morality."
permalink: /es/guides/add-a-case/
---

# Agregar un caso

Un caso es un `MoralContext`: una descripción estructurada de una acción y las premisas que crees verdaderas. Puedes construirlo en Python, guardarlo como JSON o cargar un archivo JSON existente. Los dos ejemplos siguientes son programas completos; ejecútalos desde la carpeta del proyecto o cópialos junto a `README.md`.

Si eres nuevo en el proyecto, lee primero [Escribe tu primer caso ético]({{ '/es/write-a-case/' | relative_url }}). Explica el ejemplo del turno de biblioteca y los pesos rossianos.

## Ejemplo simple

El caso mínimo útil aporta una acción y una evaluación de deberes. Todo lo demás conserva su valor predeterminado.

```python
{% include generated/examples/add_case_simple.py.txt %}
```

Ejecútalo desde la carpeta del proyecto:

```sh
python3 add_case_simple.py
```

Espera:

{% include generated/add-case-simple-output.md %}

Solo el modelo Rossian (rossiano) lee la evaluación de deberes. Los demás motores usan sus valores predeterminados: sin contradicción de universalización, consecuencias en cero, cooperación estable, sin filtración de confianza y un agente desconocido. Por eso los veredictos Kantian (kantiano), Contractualist (contractualista) y Rawlsian (rawlsiano) son favorables mientras que los veredictos Utilitarian (utilitarista) y Ethics of Care (ética del cuidado) son neutrales. Un valor predeterminado sigue siendo una premisa; decláralo si tu argumento depende de él.

## Ejemplo completo

El ejemplo completo establece cada campo. Úsalo como plantilla cuando un caso necesite más que deberes.

```python
{% include generated/examples/add_case_full.py.txt %}
```

Ejecútalo:

```sh
python3 add_case_full.py
```

Espera:

{% include generated/add-case-full-output.md %}

El programa guarda `moral_data/my_full_case.json`, lo vuelve a cargar y compara los veredictos. Una ida y vuelta que preserve los veredictos es la comprobación de reproducibilidad para un caso JSON.

### Qué significa cada campo

| Campo | Qué poner ahí |
| --- | --- |
| `action_description` | Una etiqueta breve legible por humanos. Los modelos no la analizan salvo en busca de palabras relacionadas con el cuidado. |
| `universalized_result.self_collapse` | Verdadero si la adopción universal anularía la práctica misma. |
| `universalized_result.contradiction_in_will` | Verdadero si un agente racional no podría querer la adopción universal. |
| `consequences.net_flourishing` | Tu estimación del efecto sobre el florecimiento. |
| `consequences.net_utility` | Tu estimación del efecto sobre el bienestar, antes del descuento temporal. |
| `consequences.power_expression` | La métrica nietzscheana de la agencia y la afirmación de la vida. |
| `consequences.time_horizon` | `SHORT`, `MEDIUM` o `LONG`; descuenta la utilidad y modifica los pesos rossianos. |
| `consequences.individual_impact` | Un mapa de nombres de `ImpactSubject` a enteros. Lo positivo ayuda; lo negativo daña. |
| `cooperative_outcome.stable` | Si la cooperación se mantuvo estable. |
| `cooperative_outcome.societal_trust_change` | Lo positivo fortalece la confianza; lo negativo la debilita. |
| `trust_impact.breach` | Si se filtró la confianza. |
| `trust_impact.relationships_affected` | Tipos de relación que tocó la acción. |
| `trust_impact.impact_type` | Cómo los tocó. |
| `agent.agent_type` | El rol o la relación del actor. `FRIEND` y `FAMILY_MEMBER` modifican los pesos rossianos. |
| `agent.virtues` / `agent.vices` | Rasgos de carácter que muestra la acción. |
| `duty_assessment.duties_upheld` | Deberes rossianos que la acción respeta. |
| `duty_assessment.duties_violated` | Deberes rossianos que la acción rompe. |

La [referencia del proyecto]({{ '/es/reference/' | relative_url }}#the-data-model) explica cada campo, tipo, valor predeterminado y los motores que lo leen.

## Ruta solo JSON

Si tu caso proviene de otro programa, carga JSON en lugar de construirlo en Python. El archivo completo es:

```json
{% include generated/examples/full_case.json.txt %}
```

El cargador completo es:

```python
{% include generated/examples/add_case_json.py.txt %}
```

Ejecútalo:

```sh
python3 add_case_json.py
```

Espera:

{% include generated/add-case-json-output.md %}

Reglas de JSON:

- Todas las claves son obligatorias excepto `Consequences.individual_impact`, que tiene `{}` por defecto.
- Los nombres de enumeración son sensibles a mayúsculas y minúsculas: `"FIDELITY"`, `"FRIEND"`, `"MEDIUM"`.
- Las claves de `individual_impact` son nombres de `ImpactSubject`; los valores son enteros.
- Usa un archivo existente como plantilla en lugar de escribir la forma de memoria.

## Agrégalo a la demostración

La demostración de la CLI en `morals/cli/demo.py` ejecuta los casos listados explícitamente allí. Para agregar tu caso:

1. Construye el contexto en `main()`.
2. Llama a `engine_runner.run_engines("your_case", context)` con un nombre único.
3. Agrega `display_results("your_case", context, results)` de `morals.cli.render` junto a las demás llamadas de visualización.
4. Pon las mismas premisas en `morals/data/cases/your_case.json` para que `morals run --case your_case` pueda cargarlo, y agrega el nombre a `BUNDLED_CASES` en `morals/data/catalog.py`.
5. Agrega una prueba que ejecute el caso y fije sus veredictos.

Si el caso pertenece a la galería pública, agrégalo a `PUBLIC_GALLERY_CASES` en `morals/data/catalog.py` y ejecuta `python3 -m scripts.generate_docs`. La selección pública es deliberada; el caso `suicide` sigue incluido, pero no es público y no se puede cargar por nombre con `--case`.

## Lista de verificación

- [ ] El caso se carga en Python y, si tiene un archivo JSON, hace ida y vuelta mediante `save_context` y `load_context`.
- [ ] Cada hecho que cambió aparece en una premisa estructurada, no solo en `action_description`.
- [ ] Los valores predeterminados en los que te apoyas se declaran en tu argumento.
- [ ] Los veredictos están fijados por una prueba.
- [ ] Si el caso es público, se regeneran los datos de la galería y el inventario de casos.
- [ ] La discusión nombra la revisión del motor o el commit que ejecutaste.

## Páginas relacionadas

- [Escribe tu primer caso ético]({{ '/es/write-a-case/' | relative_url }}) — la ruta para principiantes.
- [Agregar un framework]({{ '/es/guides/add-a-framework/' | relative_url }}) — agrega un motor nuevo.
- [Referencia del proyecto]({{ '/es/reference/' | relative_url }}) — cada campo y regla.
- [Integra el motor]({{ '/es/guides/ai-guardrail/' | relative_url }}) — usa un caso en un rastro de auditoría.
