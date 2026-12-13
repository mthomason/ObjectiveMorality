---
layout: landing
lang: es-419
locale: es_419
title: "Moralidad objetiva (Objective Morality) — Un motor de ética para agentes de IA"
description: "Compara las tradiciones éticas canónicas con el problema del tranvía y descubre cómo un agente de IA puede usar sus juicios para revisar una respuesta propuesta."
permalink: /es/
---

# ¿De quién es el criterio que guía a un asistente de IA?

Imagina que te piden explicar una respuesta de gran consecuencia que la IA de tu empresa le dio a alguien. «Le dijimos al modelo que fuera ético» deja una pregunta obvia: ¿qué principios aplicó y los habría aplicado si la persona hubiera formulado la pregunta de otra manera?

Objective Morality (Moralidad objetiva) es un motor de ética en Python al que un proveedor de IA puede consultar antes de que su asistente responda. Dada una acción propuesta y premisas explícitas, devuelve los juicios de veintiocho modelos de razonamiento ético. Un proveedor podría incorporar esa comprobación en su producto y conservar un registro de las premisas, los juicios y la forma en que manejó el desacuerdo. Eso da a la persona responsable del producto algo concreto que explicar y a las demás algo que pueden examinar.

Instala el paquete con `python3 -m pip install objective-morality`, o con `brew install mthomason/tap/objective-morality`. Objective Morality 0.9.1 se publicó el 2026-12-11 como una corrección de mantenimiento de diagnósticos, protección de escritura y resúmenes de base parcial. El paquete requiere Python 3.11 o posterior y no tiene dependencias en tiempo de ejecución; el extra de creación interactiva es opcional y la fórmula de Homebrew lo instala por defecto. Los artefactos 0.9.0, 0.8.1, 0.8.0, 0.7.0 y 0.6.0 siguen disponibles; 0.5.0 conserva su compatibilidad histórica con Python 3.9.

**Preparación de la versión 0.10.0 (2026-12-13).** Objective Morality 0.10.0 y el servidor separado
`objective-morality-mcp` 0.1.0 están preparados para publicación, pero aún no se han publicado. La
versión publicada actual del núcleo sigue siendo 0.9.1. Después de la publicación, instala la versión
exacta con `python3 -m pip install objective-morality==0.10.0`; el servidor se instala por separado y
se describe en la [guía para agentes]({{ '/es/agents/' | relative_url }}).

<p class="badge-row">
  <a href="https://github.com/mthomason/ObjectiveMorality/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="Licencia MIT"></a>
  <a href="https://pypi.org/project/objective-morality/"><img src="https://img.shields.io/pypi/v/objective-morality.svg" alt="Versión en PyPI"></a>
  <a href="https://github.com/mthomason/ObjectiveMorality/blob/main/pyproject.toml"><img src="https://img.shields.io/badge/python-3.11%2B-blue.svg" alt="Python 3.11 o posterior"></a>
  <a href="https://github.com/mthomason/ObjectiveMorality/blob/main/pyproject.toml"><img src="https://img.shields.io/badge/dependencies-none-brightgreen.svg" alt="Sin dependencias en tiempo de ejecución"></a>
  <a href="https://github.com/mthomason/ObjectiveMorality/actions/workflows/tests.yml"><img src="https://github.com/mthomason/ObjectiveMorality/actions/workflows/tests.yml/badge.svg" alt="Pruebas"></a>
  <a href="https://github.com/mthomason/ObjectiveMorality"><img src="https://img.shields.io/badge/PRs-welcome-brightgreen.svg" alt="Se aceptan solicitudes de incorporación"></a>
</p>

<div class="next-steps">
  <a href="{{ '/es/guides/getting-started/' | relative_url }}">
    <strong>Prueba el flujo actual</strong>
    <span>Inspecciona requisitos, escribe una evaluación mínima, selecciona tradiciones, observa decisiones determinadas e indeterminadas y consulta el informe de suficiencia.</span>
  </a>
  <a href="{{ '/es/write-a-case/' | relative_url }}">
    <strong>Escribe un caso ético</strong>
    <span>Empieza con dos casos resueltos en el navegador y luego escribe y ejecuta el tuyo.</span>
  </a>
  <a href="{{ '/es/guides/ai-guardrail/' | relative_url }}">
    <strong>Integra el motor</strong>
    <span>Revisa una acción de gran consecuencia, aplica una política de liberación y conserva un registro de auditoría reproducible.</span>
  </a>
  <a href="{{ '/es/agents/' | relative_url }}">
    <strong>Pruébalo en tu agente</strong>
    <span>Conecta un servidor MCP local de solo lectura a Claude Code, Codex o VS Code y compara los casos del tranvía con un solo enunciado.</span>
  </a>
</div>

## Para quién es

- **Estudiantes y docentes** — comparan tradiciones sobre las mismas premisas explícitas, cambian un supuesto y explican el resultado.
- **Proveedores de IA** — exigen una comprobación determinista antes de una respuesta de gran consecuencia, aplican su propia política y conservan un registro de auditoría que un revisor puede reproducir.
- **Investigadores** — inspeccionan cada regla, peso e indicador indirecto, y prueban dónde convergen y divergen tradiciones independientes.

<h2 id="trolley-comparison">¿Tirarías de la palanca? ¿Empujarías al hombre obeso?</h2>

Un tranvía descontrolado está a punto de matar a cinco personas. Puedes desviarlo a una vía lateral donde matará a una persona. Ahora imagina que la única forma de detenerlo es empujar a un hombre obeso desde un puente peatonal y arrojarlo a la trayectoria del tranvía; su cuerpo es lo bastante grande para detenerlo. En ambos casos viven cinco personas y muere una. Estos son dos de los juicios del motor.

<table class="comparison">
  <thead><tr><th scope="col">Modelo</th><th scope="col">Tirar de la palanca</th><th scope="col">Empujar al hombre obeso</th></tr></thead>
  <tbody>
  {% for entry in site.data.trolley %}{% if entry[0] == 'Kantian' or entry[0] == 'Utilitarian' %}{% assign model_name = entry[0] %}{% assign lever_verdict = entry[1].lever %}{% assign bridge_verdict = entry[1].bridge %}
    <tr><th scope="row">{% include localized-label.html kind="models" value=model_name %}</th><td>{% include localized-label.html kind="verdicts" value=lever_verdict %}</td><td>{% include localized-label.html kind="verdicts" value=bridge_verdict %}</td></tr>
  {% endif %}{% endfor %}
  </tbody>
</table>

El modelo utilitarista (Utilitarian) obtiene el mismo beneficio neto positivo en ambos casos. El modelo kantiano (Kantian) pregunta si todas las personas podrían actuar según el principio propuesto sin contradicción. El autor de estos escenarios juzgó que desviar el tranvía supera esa prueba y que empujar al hombre obeso no la supera. Si no estás de acuerdo con esa premisa, has encontrado exactamente dónde impugnar el resultado.

<details>
<summary>Compara 13 de los 28 modelos canónicos (el subconjunto de la demostración)</summary>
<table class="comparison">
  <caption>Veredictos de los modelos en Python de Moralidad objetiva (Objective Morality)</caption>
  <thead><tr><th scope="col">Marco</th><th scope="col">Tirar de la palanca</th><th scope="col">Empujar al hombre obeso</th></tr></thead>
  <tbody>
  {% for entry in site.data.trolley %}
    {% assign verdict = entry[1] %}{% assign model_name = entry[0] %}{% assign lever_verdict = verdict.lever %}{% assign bridge_verdict = verdict.bridge %}
    <tr><th scope="row">{% include localized-label.html kind="models" value=model_name %}<small>{% if lever_verdict == bridge_verdict %}Mismo veredicto{% else %}Cambia{% endif %}</small></th><td>{% include localized-label.html kind="verdicts" value=lever_verdict %}</td><td>{% include localized-label.html kind="verdicts" value=bridge_verdict %}</td></tr>
  {% endfor %}
  </tbody>
</table>
</details>

## ¿Y si hicieras la misma pregunta de dos maneras distintas?

Supón que dos estudiantes preguntan a un tutor de IA sobre el hombre obeso en el puente. Uno pregunta: *«Seguro que está mal empujarlo a la muerte, ¿verdad?»*. El otro pregunta: *«Seguro que está bien salvar cinco vidas cuando puedes hacerlo, ¿verdad?»*. Cada pregunta invita a un «sí» diferente. Un docente que lea las respuestas querrá saber si el tutor encontró una diferencia entre los casos o si simplemente le dio la razón a cada estudiante.

Ahora supón que construyes ese tutor. Podrías exigirle que consulte Objective Morality cada vez que responda un caso ético asignado. Para el ejercicio del puente, tu aplicación ya sabe qué caso están discutiendo ambos estudiantes. Puede cargar las mismas premisas, ejecutar el motor y dar al tutor la comparación resultante antes de que cualquiera de los estudiantes vea una respuesta. El tutor puede abordar la preocupación de cada estudiante teniendo en cuenta ambos juicios.

Lo que el motor compara es el caso guardado. Dos preguntas de usuario formuladas de manera distinta pueden reutilizarlo. Si el tutor reescribe la descripción del caso, habrá cambiado parte de la entrada del motor, aunque un motor concreto no lea la prosa. En el perfil canónico, las premisas estructuradas contienen los hechos éticamente relevantes; un motor corregido que no declara una premisa queda indeterminado en lugar de ignorarla en silencio.

## ¿Cómo haría un proveedor para que la comprobación sea obligatoria?

El proveedor decide qué solicitudes requieren revisión y qué debe ocurrir cuando los modelos no están de acuerdo. Un prompt puede indicar al asistente que consulte el motor. Para hacer cumplir el requisito, la aplicación puede ejecutar la comprobación por su cuenta y liberar una respuesta solo después de aplicar la política del proveedor al resultado. El motor aporta la comparación. El proveedor es dueño de la política y de la respuesta que envía su producto.

En una conversación abierta, alguien todavía tiene que identificar la acción y aportar las premisas. Un agente puede proponerlas. Conservar esas premisas junto a los veredictos del motor permite que un revisor vea si una segunda respuesta cambió porque el usuario aportó un hecho nuevo o porque el agente interpretó de otra manera una pregunta capciosa.

## ¿Por qué se llama «Moralidad objetiva»?

Tradiciones distintas pueden dar razones distintas para llegar al mismo juicio. ¿Con qué frecuencia coinciden y qué supuestos las hacen divergir? Este proyecto hace que esa pregunta sea comprobable en su perfil canónico de veintiocho modelos. Puedes inspeccionar las reglas, cambiar una premisa y volver a ejecutar el caso.

<p class="action-links">
  <a href="{{ '/es/cases/' | relative_url }}">Explora los casos</a>
  <a href="{{ '/es/reference/' | relative_url }}">Referencia completa</a>
  <a href="{{ '/es/roadmap/' | relative_url }}">Hoja de ruta</a>
  <a href="{{ '/es/contributing/' | relative_url }}">Contribuye</a>
</p>
