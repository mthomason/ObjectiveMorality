# Objective Morality (Moralidad objetiva)

[English](../README.md) · [简体中文](README.zh-CN.md) · **Español**

[![Licencia MIT](https://img.shields.io/badge/license-MIT-blue.svg)](../LICENSE)
[![PyPI](https://img.shields.io/pypi/v/objective-morality.svg)](https://pypi.org/project/objective-morality/)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](../pyproject.toml)
[![Sin dependencias en tiempo de ejecución](https://img.shields.io/badge/dependencies-none-brightgreen.svg)](../pyproject.toml)
[![Compilación de la documentación](https://github.com/mthomason/ObjectiveMorality/actions/workflows/docs-build.yml/badge.svg)](https://github.com/mthomason/ObjectiveMorality/actions/workflows/docs-build.yml)
[![Pruebas](https://github.com/mthomason/ObjectiveMorality/actions/workflows/tests.yml/badge.svg)](https://github.com/mthomason/ObjectiveMorality/actions/workflows/tests.yml)
[![Documentación](https://img.shields.io/badge/docs-om.everydayapps.com-0aa0d5.svg)](https://om.everydayapps.com/es/)
[![Se aceptan PR](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](https://github.com/mthomason/ObjectiveMorality/issues)

Si alguien pregunta por qué tu asistente de IA dio un consejo de gran consecuencia, ¿puedes mostrar qué principios aplicó? ¿Volvería a aplicar esos principios si el usuario formulara la pregunta de otra manera?

Objective Morality (Moralidad objetiva) es un motor de ética en Python que una aplicación puede llamar antes de que su asistente responda o actúe. Quien llama aporta una acción propuesta y las premisas que ha evaluado. Veintiocho modelos de razonamiento ético evalúan ese caso, y cada uno devuelve su propio veredicto. Un proveedor puede conservar las entradas y los veredictos junto a la decisión que tomó, para que quien revise la respuesta pueda reproducir la comparación y cuestionar un supuesto concreto.

La entrada canónica es un documento de caso con premisas por clave (`objective-morality-case`): valores exactos, restricciones o motivos de inaplicabilidad; una premisa ausente significa desconocida. El motor no promedia los veintiocho veredictos en una sola respuesta; el valor GOOD/BAD/NEUTRAL que se muestra para comparar es una proyección con pérdida, no un consenso.

**[Prueba el perfil canónico](https://om.everydayapps.com/es/guides/getting-started/)** · **[Escribe un caso ético](https://om.everydayapps.com/es/write-a-case/)** · **[Integra el motor](https://om.everydayapps.com/es/guides/ai-guardrail/)**

También: [Casos](https://om.everydayapps.com/es/cases/) · [Referencia completa](https://om.everydayapps.com/es/reference/) · [Hoja de ruta](https://om.everydayapps.com/es/roadmap/) · [Contribuir](https://om.everydayapps.com/es/contributing/)

<a id="try-agent"></a>
## Pruébalo en tu agente

**[Conecta Claude Code, OpenAI Codex o VS Code](https://om.everydayapps.com/dev/es/agents/)** a un
servidor local de solo lectura del Model Context Protocol. Expone cuatro herramientas —catálogo,
evaluación, comparación y creación de casos pregunta por pregunta— por stdio. No necesita cuenta,
clave de API, telemetría ni puerto de escucha; tu cliente de IA puede transmitir las entradas y los
resultados a su proveedor.

Una vez instalado y conectado el servidor, pide:

> Usa Objective Morality para comparar tirar de la palanca con empujar al hombre desde el puente.
> Muestra a Kant, al utilitarismo y a Rawls. ¿Qué juicios cambiaron? ¿Qué supuestos aportó quien
> escribió el caso?

La [guía para agentes](https://om.everydayapps.com/dev/es/agents/) (la guía de desarrollo hasta la promoción de la documentación 0.10.0) incluye el selector de cliente, los
requisitos, la configuración copiable, el resultado verificado, un experimento de una sola premisa,
la entrevista del reembolso y las instrucciones de eliminación. El servidor
(`objective-morality-mcp` 0.1.0) está preparado para publicación, pero aún no se ha publicado; la
guía separa los comandos posteriores a la publicación de la ruta local con wheelhouse. Una vez
publicado, el servidor se instala con:

```sh
python3 -m pip install objective-morality-mcp==0.1.0
# o sin instalación persistente:
uvx objective-morality-mcp==0.1.0
```

## Contenido

- [¿Tirarías de la palanca? ¿Empujarías al hombre obeso?](#trolley)
- [Pruébalo en tu agente](#try-agent)
- [Instalación](#install)
- [Responder veinte preguntas](#twenty-questions)
- [Pruébalo en dos minutos](#two-minutes)
- [Escribe un caso ético](#make-a-case)
- [Integra el motor](#integrate)
- [Referencia de marcos](#framework-reference)
- [Profundiza](#go-deeper)
- [Autoría](#authorship)
- [Licencia](#license)

<a id="trolley"></a>
## ¿Tirarías de la palanca? ¿Empujarías al hombre obeso?

Un tranvía descontrolado se dirige hacia cinco personas. Tirar de una palanca lo desvía a una vía donde muere una persona. En un segundo escenario, la única forma de detenerlo es empujar a un hombre obeso desde un puente peatonal y arrojarlo a la trayectoria del tranvía; su cuerpo es lo bastante grande para detenerlo. En ambos casos viven cinco personas y muere una. Así evalúa el motor los documentos con premisas por clave [del caso de la palanca](../morals/data/cases_v2/trolley_multitradition.json) y [del caso del puente](../morals/data/cases_v2/trolley_bridge_multitradition.json) incluidos en el repositorio.

<!-- BEGIN GENERATED: trolley -->
| Modelo | Tirar de la palanca | Empujar al hombre obeso |
| --- | --- | --- |
| Kantian | Permissible From Inclination | Impermissible Perfect Duty |
| Utilitarian | Optimal | Optimal |
| Aristotelian | Not Assessed | Not Assessed |
| Contractualist | Justifiable | Unjustifiable |
| Rossian | Prima Facie Overridden | Prima Facie Overridden |
| Ethics of Care | Uncaring | Uncaring |
| Rawlsian | Not applicable | Not applicable |
| Buddhist | Mixed | Unskillful |
| Confucian | Unrefined | Unformed |
| Mohist | Group Harm | Group Harm |
| Natural Law | Licit Side Effect | Disordered Object |
| Stoic | Appropriate Action | Wrong Action |
| Ubuntu | Relationally Idle | Violates Recognition |
<!-- END GENERATED: trolley -->

El veredicto utilitarista se mantiene porque ambos escenarios asignan el mismo beneficio neto positivo. El veredicto kantiano cambia porque el autor del escenario juzgó que desviar el tranvía supera la prueba de universalización y que empujar al hombre obeso no la supera. Quien discrepe de ese juicio puede cambiar la premisa y volver a ejecutar el caso. El nombre del proyecto plantea una pregunta. **¿Dónde convergen distintas tradiciones éticas y qué supuestos explican sus desacuerdos?**

<a id="install"></a>
## Instalación

Objective Morality 0.9.1 se publicó el 2026-12-11 como una [GitHub Release](https://github.com/mthomason/ObjectiveMorality/releases/tag/v0.9.1) inmutable, y en [TestPyPI](https://test.pypi.org/project/objective-morality/0.9.1/) y [PyPI](https://pypi.org/project/objective-morality/0.9.1/). Es una versión de mantenimiento: corrige los diagnósticos de evaluación y la protección del sistema de archivos ante fallos de escritura, y anota los juicios de base parcial en los resúmenes concisos. No cambió ninguna regla filosófica, definición de premisa ni veredicto canónico. El paquete requiere Python 3.11 o posterior; el motor y los comandos no interactivos existentes no tienen dependencias de ejecución. El extra interactivo es opcional y la fórmula de Homebrew lo instala por defecto. Los artefactos 0.9.0, 0.8.1, 0.8.0, 0.7.0 y 0.6.0 siguen disponibles; 0.5.0 conserva su compatibilidad histórica con Python 3.9.

**Preparación de la versión 0.10.0 (2026-12-13).** Objective Morality 0.10.0 y el servidor separado `objective-morality-mcp` 0.1.0 están preparados para publicación, pero **aún no se han publicado**. Los comandos siguientes instalan el paquete actual 0.9.1 hasta que se publique la nueva versión. Después de la publicación, la versión exacta 0.10.0 se instalará con `python3 -m pip install objective-morality==0.10.0`; el servidor MCP es una instalación separada.

```sh
python3 -m pip install objective-morality

# La experiencia interactiva mejorada (opcional):
python3 -m pip install 'objective-morality[interactive]'
```

Los usuarios de Homebrew pueden instalar la misma versión desde el tap público; la fórmula incluye el extra interactivo:

```sh
brew install mthomason/tap/objective-morality
```

Ambos comandos instalan el script de consola `morals` y el paquete Python `morals`, incluidos los 35 casos públicos con premisas por clave y los documentos de caso con premisas por clave. `python3 -m morals` se comporta de forma idéntica.

Los comandos de evaluación, selección, requisitos, adaptadores seleccionados y suficiencia forman parte de la superficie publicada de 0.9.1; usa la [guía de inicio](https://om.everydayapps.com/es/guides/getting-started/). Quienes quieran cambiar el motor deben clonar el repositorio e instalarlo en modo editable; consulta [Contribuir](https://om.everydayapps.com/es/contributing/).

<a id="twenty-questions"></a>
## Responder veinte preguntas

No necesitas escribir Python ni JSON para crear un caso. Instala el extra opcional e inicia el flujo guiado:

```sh
python3 -m pip install 'objective-morality[interactive]'
morals new --interactive
```

El flujo pregunta por la acción, un nombre de caso y una o más tradiciones, y luego genera preguntas booleanas, enumeradas, enteras, de texto, de lista y de mapa a partir de los contratos de premisa de los motores elegidos. Cada opción con nombre lleva una explicación breve. Después de cada respuesta se vuelven a evaluar los motores elegidos, así que una tradición cuyo veredicto ya está establecido no se sigue preguntando.

Cada pregunta es opcional. Puedes omitirla y dejar la premisa desconocida, registrar un rango o un conjunto de valores posibles cuando no estés seguro, marcarla como inaplicable con una razón obligatoria, volver para corregir una respuesta anterior o terminar con un caso incompleto. Una premisa sin responder nunca se rellena con falso, cero o una colección vacía; una lista vacía intencional se registra como respuesta.

```sh
morals new --interactive -o my_case.json
morals new --interactive --resume my_case.json
morals new --interactive --engine kantian --engine rossian --report my_case.report.md
```

El archivo guardado es el mismo documento `objective-morality-case` que usan los demás comandos. `morals run my_case.json --engine kantian` reproduce el informe, y `validate`, `compare`, `sweep` y `batch` también lo aceptan. Los mensajes mejorados necesitan Questionary; sin él, o cuando la entrada estándar no es un terminal, el comando recurre a un menú numerado; `--plain` fuerza ese modo. El flujo es totalmente sin conexión y no llama a un modelo. La [guía de Veinte preguntas](https://om.everydayapps.com/es/guides/interactive/) contiene el recorrido completo, los controles y los límites.

<a id="two-minutes"></a>
## Pruébalo en dos minutos

Con el paquete instalado, ejecuta la demostración con Python 3.11 o posterior:

```sh
python3 -m morals demo
```

La demostración carga dos documentos de caso del tranvía con premisas por clave y, a través de 13 tradiciones seleccionadas, imprime un informe de evaluación autoritativo para cada uno. El paquete incluye 35 casos públicos con premisas por clave para compatibilidad, pruebas y la galería histórica, además de los documentos con premisas por clave del flujo actual. La demostración completa es opcional; la ruta más corta de abajo crea un solo caso. El perfil canónico de 28 motores y el documento de caso con premisas por clave son la superficie evaluada de 0.9.1. Desde un clon, `python3 -m morals demo` también funciona sin instalar; [Contribuir](https://om.everydayapps.com/es/contributing/) explica la configuración editable.

El mismo comando `morals` evalúa un caso y ofrece una interfaz legible por máquina. Ejecuta `python3 -m morals --help` para ver la lista de comandos, o prueba:

```sh
python3 -m morals cases
python3 -m morals new --case trolley_incomplete -o my_case.json
python3 -m morals run --case trolley_incomplete --detail full
python3 -m morals compare my_case.json my_case.json
python3 -m morals sweep my_case.json --premise kantian.maxim_fails_conception --values false,true
python3 -m morals batch --bundled
python3 -m morals schema
```

`morals new` escribe un documento de caso con premisas por clave válido y editable: una plantilla vacía o una copia de un caso incluido, con claves o completo. Salvo que `--engine` seleccione un subconjunto, `morals run` evalúa todos los motores canónicos. El texto y Markdown admiten `--detail summary`, `--detail summary` (predeterminado) y `--detail verbose`; `full` es un alias de `verbose`. JSON es el documento completo y versionado `evaluation-report`. `morals compare` evalúa dos casos e informa qué premisas difieren, qué veredictos cambiaron y si cada motor está determinado o indeterminado. `morals sweep` varía una premisa escalar exacta dentro de un dominio probado e informa dónde cambian los estados o veredictos y dónde se mantienen estables; `morals batch` evalúa muchos casos e informa distribuciones descriptivas sin agrupar casos no relacionados. Los tres aceptan `--engine`. Un veredicto moral desfavorable es un resultado, no un error: `run` sale con 0 tanto si un motor dice que la acción es permisible como si dice que es impermisible. Un motor indeterminado no es un veredicto neutral. La [guía de la CLI](https://om.everydayapps.com/es/guides/cli/) cubre la autoría de casos, la comparación, el análisis de sensibilidad, la evaluación por lotes, los formatos de informe, el esquema de entrada y los códigos de salida.

La versión 0.7.0 añadió el informe de suficiencia separado, que se mantiene en 0.8.0, 0.8.1, 0.9.0, 0.9.1 y la preparación de 0.10.0. Con una instalación 0.9.1 o 0.10.0:

```sh
python3 -m morals analyze partial.json --engine kantian --reason
python3 -m morals analyze partial.json --engine rawlsian --require-determined --format json
```

La API de Python es `analyze_sufficiency`; el documento JSON pertenece a la familia versionada `sufficiency`. Informa escaneos finitos, relevancia, razones establecidas e hipotéticas, adquisición, pruebas simbólicas, determinación del perfil y agotamiento del presupuesto, sin producir un consenso ni un veredicto agregado. Los resultados no admitidos, incompletos, desconocidos y fallidos no son veredictos. La [guía de análisis](https://om.everydayapps.com/es/guides/analyze/) y la [semántica del análisis](https://om.everydayapps.com/research/analysis-semantics/) forman parte de la documentación estable; consulta también el [registro de aceptación y publicación de 0.7.0](https://om.everydayapps.com/design/0.7-acceptance/) y el [registro de aceptación y publicación de 0.8.0](https://om.everydayapps.com/design/0.8-acceptance/). La documentación de desarrollo sigue en `/dev/`.

<a id="make-a-case"></a>
## Escribe un caso ético

Prometiste cubrir el turno de biblioteca de una amiga. Una compañera de clase te pide ayuda para estudiar y te vas a ayudarla sin organizar quién cubra el turno. Tu beneficencia y tu fidelidad tiran en direcciones distintas.

La entrada canónica es un documento de caso con premisas por clave. Guarda este JSON como `library_shift.json`:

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

Después ejecuta el motor rossiano:

```sh
python3 -m morals run library_shift.json --engine rossian --detail full
```

La fidelidad es un deber de obligación perfecta; con el mismo grado, pesa más que la beneficencia, y el veredicto es **Prima Facie Overridden**. Si pones `duty_assessment.duties_violated` en `[]` y `rossian.violated_degrees` en `{}`, ningún deber listado queda violado y el veredicto pasa a **Not Overridden**. El hecho modificado entra en la premisa, no en la prosa. La [guía para principiantes](https://om.everydayapps.com/es/write-a-case/) recorre este ejercicio.

### API heredada de caso completo

El paquete conserva la API 0.6 de caso completo (`MoralContext`, `MoralEngineRunner.run_engines`) por compatibilidad y para registros históricos. El bloque generado de abajo lo mantiene `scripts.generate_docs`. Un caso completo da un valor predeterminado a cada premisa clásica, así que no puede expresar una premisa desconocida; los motores corregidos que necesitan una premisa fuera del conjunto clásico quedan indeterminados en él. Usa el documento con premisas por clave de arriba para la ruta canónica.

<!-- BEGIN GENERATED: first-case-code -->
```python
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Run the keyed library-shift case and print its evaluation report.

The document supplies only the Rossian premises the case assessed. A premise
that is absent is unknown: the report keeps that fact visible instead of
substituting a default.
"""

from morals import (
	MoralEngineRunner,
	build_evaluation_report,
	parse_case_document,
	render_text,
)

DOCUMENT = {
	"format": "objective-morality-case",
	"version": "1",
	"label": "library_shift",
	"action": (
		"I promised to cover a friend's library shift. "
		"I left to help a classmate study, without arranging cover."
	),
	"premises": {
		"duty_assessment.duties_upheld": {"value": ["BENEFICENCE"]},
		"duty_assessment.duties_violated": {"value": ["FIDELITY"]},
		"rossian.upheld_degrees": {"value": {"BENEFICENCE": "MODERATE"}},
		"rossian.violated_degrees": {"value": {"FIDELITY": "MODERATE"}},
	},
}


def main() -> None:
	"""Evaluate the case with the Rossian engine and render the report."""
	runner = MoralEngineRunner(select=["rossian"])
	loaded = parse_case_document(DOCUMENT, runner.profile)
	result = runner.run_case(loaded.action, loaded.case)
	report = build_evaluation_report(result)
	print(render_text(report, "summary"))


if __name__ == "__main__":
	main()
```
<!-- END GENERATED: first-case-code -->

Salida heredada del caso completo, registrada por el generador:

<!-- BEGIN GENERATED: first-case-output -->
```text
Evaluation report: library_shift

Action: I promised to cover a friend's library shift. I left to help a classmate
        study, without arranging cover.
Profile: 1 selected engine
Supplied premises: 4

Outcome: 1 determinate.

Verdicts:
  Rossian: Prima Facie Overridden

Comparison projection (lossy): GOOD 0, BAD 1, NEUTRAL 0
Caveat: GOOD/BAD/NEUTRAL is a lossy comparison projection, not agreement or a
        replacement verdict.

Engine: 0.10.0 | Detail: --detail standard | JSON: --format json
```
<!-- END GENERATED: first-case-output -->

La [guía para principiantes](https://om.everydayapps.com/es/write-a-case/) completa recorre el documento de caso con premisas por clave, el JSON guardado y los errores comunes. Para añadir un caso propio, consulta [Añadir un caso](https://om.everydayapps.com/es/guides/add-a-case/).

**Qué significa aquí la reproducibilidad.** Dos preguntas de usuario formuladas de manera distinta pueden evaluarse con el mismo caso guardado. Si el agente reescribe el texto de la acción, habrá cambiado parte de la entrada del motor, aunque un motor concreto no lea la prosa. La promesa es más estrecha: el mismo documento de caso, configuración del motor y revisión del motor producen los mismos veredictos.

<a id="integrate"></a>
## Integra el motor

Una aplicación está a punto de enviar un informe confidencial de un cliente. Antes de enviarlo, verifica el destinatario contra una lista de acceso autoritativa:

- **Destinatario verificado y autorizado** → apto para el envío.
- **Destinatario conocido como no autorizado** → bloqueado.
- **Destinatario desconocido** → revisión humana.

El motor juzga las premisas estructuradas. Cada tradición devuelve su propio veredicto; el veredicto cambia solo cuando cambian las premisas que esa tradición lee. Para el caso autorizado, los motores contractualista y nietzscheano devuelven sus propios juicios; cuando la entrada registra una ruptura de confianza para el informe mal dirigido, esos juicios pueden cambiar porque cambiaron las premisas de confianza. Las etiquetas exactas dependen de las premisas que aporte la aplicación. El motor no sabe quién está en la lista de acceso; la aplicación aporta ese hecho. El ejemplo usa una pequeña lista de acceso local y una bandeja de salida en memoria: la aplicación busca al destinatario, elige las premisas que puede establecer, ejecuta el motor, aplica la política del proveedor y añade el informe solo cuando la decisión permite el envío.

Un registro de auditoría guardado conserva las premisas, la evidencia de autorización, cada veredicto, la versión del motor y la revisión exacta del código fuente, la versión de la política, el ID de la solicitud, la marca de tiempo aportada por quien llama y la decisión con su motivo. Un registro histórico de caso completo se compara con una reevaluación actual bajo su perfil registrado; no se afirma que reproduzca las reglas retiradas, y un motor corregido que lee premisas nuevas quedará indeterminado. Un registro 0.8 con premisas por clave se reevalúa y separa los resultados registrados de los reevaluados. La reproducción compara los veredictos, la decisión de política, la versión del paquete, la revisión del código fuente del motor y la versión de la política. Es una comprobación de reproducibilidad, no una prueba de que el registro nunca se editó: una premisa modificada puede producir el mismo veredicto.

El recorrido completo está en [Integra el motor](https://om.everydayapps.com/es/guides/ai-guardrail/). Instala el paquete (`python3 -m pip install objective-morality`) y ejecuta el ejemplo:

```sh
cp docs/assets/examples/guardrail.py ./guardrail.py   # desde un clon
python3 guardrail.py
morals replay report_audit.json
```

El paso de copia requiere un clon; también puedes descargar el ejemplo del repositorio. Con el paquete instalado, el script importa `morals` desde cualquier carpeta. `morals replay` es el equivalente instalado de `python3 -m scripts.replay_audit`. El script escribe `report_audit.json` en la carpeta actual; los casos incluidos se cargan desde el paquete, así que no se necesita una carpeta `moral_data`.

<a id="framework-reference"></a>
## Referencia de marcos

Estos son modelos explícitos de tradiciones filosóficas. La [referencia completa](https://om.everydayapps.com/es/reference/) explica cada regla, entrada, enumeración y campo JSON.

| Marco | Pregunta que explora la implementación | Vocabulario de veredictos (en inglés en ejecución) |
| --- | --- | --- |
| Kantian (kantiano) | ¿Sobrevive la máxima a la universalización y se trata a la humanidad como fin? | Impermissible perfect duty, Impermissible imperfect duty, Obligatory from duty, Obligatory without moral worth, Permissible from duty, Permissible from inclination |
| Utilitarian (utilitarista) | ¿Es el acto al menos tan bueno como cada alternativa factible? | Optimal, Tied optimal, Trivially optimal, Suboptimal, Undetermined |
| Aristotelian (aristotélico) | ¿Qué expresan la acción y la disposición del agente sobre su carácter? | Virtuous, Continent, Incontinent, Vicious, Not assessed |
| Contractualist (contractualista) | ¿Podría una persona con legitimidad rechazar razonablemente el principio que permite el acto? | Justifiable, Unjustifiable, Undetermined, Not applicable |
| Rossian (rossiano) | ¿Pueden ordenarse los deberes prima facie cumplidos y violados? | Not overridden, Prima facie overridden, Judgment required, Insufficient information |
| Nietzschean (nietzscheano) | ¿Qué tipo de valoración expresa la acción? | Noble valuation, Slave valuation, Mixed valuation, Undiagnosed |
| Ethics of Care (ética del cuidado) | ¿Responde la acción a cada persona concreta a la que se cuida? | Caring, Uncaring, Neutral, Insufficient information |
| Rawlsian (rawlsiano) | ¿Satisface la estructura básica la justicia como equidad? | Just basic structure, Violates equal basic liberties, Violates fair value of political liberties, Violates fair equality of opportunity, Violates difference principle |
| Buddhist (budista) | ¿Son hábiles la intención y sus raíces? | Skillful, Mixed, Unskillful, Undetermined |
| Confucian (confuciano) | ¿Es la acción humana, ritualmente adecuada, justa, filial y bien ordenada en el cuidado? | Exemplary, Ritualistic, Unrefined, Petty, Unfilial, Public duty violated, Ungraded care, Unformed |
| Mohist (mohista) | ¿Promueve el cuidado inclusivo el beneficio para todos? | Right, Partial care, Unestablished, No benefit, Harmful, Group harm, Exclusionary, Aggressive war |
| Natural Law (ley natural) | ¿Está el acto ordenado en objeto, fin, medios y circunstancias? | Ordinate, Indifferent, Licit side effect, Disordered object, Disordered intention, Disordered means, Disordered circumstances |
| Stoic (estoico) | ¿Usa el agente correctamente el indiferente? | Right action, Appropriate action, Wrong action, Outside control |
| Ubuntu | ¿Promueve la acción una identidad compartida basada en la buena voluntad? | Harmonious, Goodwill without identity, Identity without goodwill, Costly harmony, Harms flourishing, Discordant, Violates recognition, Relationally idle |
| Divine Command (Adams) (mandato divino) | ¿Existe una demanda divina real, autoritativa y coherente con el amor? | Obligatory, Wrong, Permitted, Supererogatory, Not binding, Conflict, Undetermined |
| Existentialist (Beauvoir/Sartre) (existencialista) | ¿Afirma o niega la libertad el modo de existencia? | Freedom affirmed, Freedom denied, Ambiguous, Undetermined |
| Islamic (Ashʿarī) (islámica) | ¿Cuál es la calificación revelada evaluada? | Obligatory, Recommended, Permitted, Disapproved, Forbidden, Interpretive conflict, Undetermined |
| Jewish (Maimonidean) (judía) | ¿Cómo sirve el acto al bienestar del cuerpo y del alma? | Body and soul, Body only, Soul only, Body against soul, Soul against body, Neither, Harmful, Conventional detail, Violates prohibition, Conflict, Undetermined |
| Bhagavad Gītā | ¿Se cumple el svadharma como acción desapegada? | Dharma fulfilled, Dharma fulfilled for world, Dharma neglected, Attached action, Dharma conflict, Undetermined |
| Jain (jainista) | ¿Es el daño intencionado, descuidado o cuidadosamente minimizado? | Careful nonharm, Careless action, Graded harm, Careless harm, Violent intention, Vow violation, Perspective undetermined |
| Daoist (daoísta) | ¿Es el modo de intervención no forzado y receptivo? | Effortless responsiveness, Contrived action, Coercive action, Perspective undetermined |
| Pragmatist (Dewey) (pragmatista) | ¿Es la investigación falible, probada y abierta a revisión? | Warranted experiment, Unreflective habit, Dogmatic fixation, Inquiry foreclosed, Plural demands unresolved, Inquiry incomplete, No problem |
| Capabilities (Nussbaum) (capacidades) | ¿Alcanza la intervención el umbral de capacidades centrales? | Meets threshold, Falls short, Partially meets, Incomparable, Not applicable, Undetermined |
| Rights (Hohfeldian) (derechos) | ¿Se respeta, se infringe justificadamente o se viola el incidente alegado? | Rights respected, Rights infringed justified, Rights violated, Rights conflict, Rights prioritized, Not applicable, Undetermined |
| Discourse Ethics (Habermas) (ética del discurso) | ¿Podrían todas las personas afectadas aceptar la norma en condiciones válidas de discurso? | Discursively justified, Discursively unjustified, Discourse conditions unmet, Justification underdetermined, Application uncertain, No normative claim |
| Sentimentalism (Humean) (sentimentalismo) | ¿Qué aprobaría un espectador corregido en el rasgo que expresa la acción? | Approved, Approved as artificial, Disapproved, Mixed, Undetermined |
| Environmental (Leopold) (ambiental) | ¿Preserva la acción la integridad, estabilidad y belleza de la comunidad biótica? | Preserves integrity, Partially preserves, Harms integrity, Mixed, Not applicable, Undetermined |
| Epicurean (epicúreo) | ¿Tiende la elección a una vida tranquila y corporalmente serena para el agente? | Choiceworthy, Unchoiceworthy, Unjust but secure, Neutral, Undetermined |

Comparar estos juicios permite a los estudiantes preguntar dónde convergen tradiciones independientes y dónde divergen sus razones. En la evaluación o el entrenamiento de agentes, una pregunta de usuario formulada de otra manera puede evaluarse con el mismo caso guardado; si el agente reescribe la descripción del caso, habrá cambiado parte de la entrada.

<a id="go-deeper"></a>
## Profundiza

- [Referencia completa del proyecto](https://om.everydayapps.com/es/reference/) — cada archivo, clase, campo, enumeración, regla de motor, campo JSON, script y limitación.
- [Añadir un caso](https://om.everydayapps.com/es/guides/add-a-case/) — un ejemplo mínimo, un ejemplo completamente especificado y la ruta de solo JSON.
- [Añadir un marco](https://om.everydayapps.com/es/guides/add-a-framework/) — implementa y registra un motor nuevo.
- [Explora los casos](https://om.everydayapps.com/es/cases/) — comparaciones curadas con premisas que puedes inspeccionar.
- [Hoja de ruta](https://om.everydayapps.com/es/roadmap/) — lo hecho, lo próximo y lo que el proyecto no hará.
- [Paquete en PyPI](https://pypi.org/project/objective-morality/) — instala el paquete publicado e inspecciona sus metadatos.
- [Registro de cambios](https://github.com/mthomason/ObjectiveMorality/blob/main/CHANGELOG.md) — la preparación de 0.10.0 y los registros de versiones anteriores.
- [Contribuir](https://om.everydayapps.com/es/contributing/) — configuración, estándares y cómo añadir un caso o un motor.

<a id="authorship"></a>
## Autoría

El motor y la documentación original fueron **escritos a mano, con cariño, por [Michael Thomason](https://github.com/mthomason)**. Las actualizaciones recientes se desarrollan con agentes de programación con IA bajo su revisión. Los juicios morales, la selección de casos y la decisión de publicar siguen siendo decisiones humanas.

<a id="license"></a>
## Licencia

Las versiones actuales y futuras están licenciadas bajo la [Licencia MIT](../LICENSE). Las revisiones anteriores, hasta el commit `26b824a`, se dedicaron al dominio público bajo la Unlicense y siguen disponibles bajo esos términos; esa dedicación no se revoca. El texto histórico de la Unlicense se conserva en Git en el [commit 26b824a](https://github.com/mthomason/ObjectiveMorality/blob/26b824a42cd8cf14f9b54a8595b701c71b0263f0/LICENSE). El aviso MIT nombra a Michael Thomason como titular de los derechos de autor. La [página de licencia](https://om.everydayapps.com/es/license/) explica la historia en lenguaje sencillo.

Se agradecen los informes de problemas y las solicitudes de incorporación.
