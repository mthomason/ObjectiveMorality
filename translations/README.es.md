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

Objective Morality (Moralidad objetiva) es un motor de ética en Python que una aplicación puede llamar antes de que su asistente responda o actúe. Quien llama aporta una acción propuesta y las premisas que considera verdaderas. Ocho modelos de razonamiento ético evalúan ese caso. Un proveedor puede conservar las entradas y los veredictos junto a la decisión que tomó, para que quien revise la respuesta pueda reproducir la comparación y cuestionar un supuesto concreto.

**[Prueba el flujo 0.6](https://om.everydayapps.com/es/guides/getting-started/)** · **[Escribe un caso ético](https://om.everydayapps.com/es/write-a-case/)** · **[Integra el motor](https://om.everydayapps.com/es/guides/ai-guardrail/)**

También: [Casos](https://om.everydayapps.com/es/cases/) · [Referencia completa](https://om.everydayapps.com/es/reference/) · [Hoja de ruta](https://om.everydayapps.com/es/roadmap/) · [Contribuir](https://om.everydayapps.com/es/contributing/)

## Contenido

- [¿Tirarías de la palanca? ¿Empujarías a la persona?](#trolley)
- [Instalación](#install)
- [Pruébalo en dos minutos](#two-minutes)
- [Escribe un caso ético](#make-a-case)
- [Integra el motor](#integrate)
- [Referencia de marcos](#framework-reference)
- [Profundiza](#go-deeper)
- [Autoría](#authorship)
- [Licencia](#license)

<a id="trolley"></a>
## ¿Tirarías de la palanca? ¿Empujarías a la persona?

Un tranvía descontrolado se dirige hacia cinco personas. Tirar de una palanca lo desvía a una vía donde muere una persona. En un segundo escenario, la única forma de detenerlo es empujar a alguien desde un puente peatonal. En ambos casos viven cinco personas y muere una. Así evalúa el motor el [caso de la palanca](../morals/data/cases/trolley_switch.json) y el [caso del puente](../morals/data/cases/trolley_fat_man.json) incluidos en el repositorio.

<!-- BEGIN GENERATED: trolley -->
| Modelo | Tirar de la palanca | Empujar a la persona |
| --- | --- | --- |
| Kantian | Permissible | Impermissible |
| Utilitarian | Permissible | Permissible |
| Aristotelian | Virtuous | Continent |
| Contractualist | Permissible | Impermissible |
| Rossian | Permissible | Impermissible |
| Nietzschean | Slave Good | Slave Bad |
| Ethics of Care | Neutral | Uncaring |
| Rawlsian | Just | Unjust |
<!-- END GENERATED: trolley -->

El veredicto utilitarista se mantiene porque ambos escenarios asignan el mismo beneficio neto positivo. El veredicto kantiano cambia porque el autor del escenario juzgó que desviar el tranvía supera la prueba de universalización y que empujar a la persona no la supera. Quien discrepe de ese juicio puede cambiar la premisa y volver a ejecutar el caso. El nombre del proyecto plantea una pregunta. **¿Dónde convergen distintas tradiciones éticas y qué supuestos explican sus desacuerdos?**

<a id="install"></a>
## Instalación

Objective Morality 0.7.0 es la versión de este árbol de código. La versión 0.6.0 fue la última versión publicada antes; consulta la página de la versión del proyecto para conocer el estado actual de publicación. Ambas versiones requieren Python 3.11 o posterior y no tienen dependencias en tiempo de ejecución. Los artefactos 0.5.0 siguen disponibles en [PyPI](https://pypi.org/project/objective-morality/) con su compatibilidad histórica con Python 3.9. Si tu índice de paquetes todavía sirve 0.5.0, instala la versión 0.6.0 desde una copia de su etiqueta hasta que se actualice el índice.

```sh
python3 -m pip install objective-morality
```

Esto instala el script de consola `morals` y el paquete Python `morals`, incluidos los 15 casos incluidos. `python3 -m morals` se comporta de forma idéntica.

Los comandos de evaluación, selección, requisitos y adaptadores seleccionados forman parte de 0.6.0; usa la [guía de inicio 0.6](https://om.everydayapps.com/es/guides/getting-started/). Quienes quieran cambiar el motor deben clonar el repositorio e instalarlo en modo editable; consulta [Contribuir](https://om.everydayapps.com/es/contributing/).

<a id="two-minutes"></a>
## Pruébalo en dos minutos

Con el paquete instalado, ejecuta la demostración con Python 3.11 o posterior:

```sh
python3 -m morals demo
```

La demostración ejecuta nueve casos seleccionados e imprime las premisas, los veredictos de los marcos, sus agrupaciones más amplias de bueno/malo/neutral y un informe de tensiones seleccionadas entre motores. El paquete incluye 15 casos; los otros seis se usan en las pruebas y en la galería curada. La demostración completa es opcional; la ruta más corta de abajo crea un solo caso. Desde un clon, `python3 -m morals demo` también funciona sin instalar; [Contribuir](https://om.everydayapps.com/es/contributing/) explica la configuración editable.

El mismo comando `morals` evalúa un caso y ofrece una interfaz legible por máquina. Ejecuta `python3 -m morals --help` para ver la lista de comandos, o prueba:

```sh
python3 -m morals cases
python3 -m morals new --case trolley_switch -o my_case.json
python3 -m morals run --case trolley_switch
python3 -m morals compare --case trolley_switch --case trolley_fat_man
python3 -m morals sweep --case trolley_switch --premise consequences.net_utility --from -20 --to 20 --step 1
python3 -m morals batch --bundled
python3 -m morals schema
```

`morals new` escribe un punto de partida válido y editable: los valores predeterminados del modelo, o una copia de un caso público incluido. `morals compare` evalúa dos casos e informa qué premisas difieren, qué veredictos cambiaron y si su clasificación bueno/malo/neutral también cambió. `morals sweep` varía una premisa escalar dentro de un dominio probado e informa dónde cambian los veredictos y dónde se mantienen estables; `morals batch` evalúa muchos casos e informa distribuciones descriptivas y recuentos de acuerdo. Un veredicto moral desfavorable es un resultado, no un error: `run` sale con 0 tanto si un motor dice que la acción es permisible como si dice que es impermisible. La [guía de la CLI](https://om.everydayapps.com/es/guides/cli/) cubre la autoría de casos, la comparación, el análisis de sensibilidad, la evaluación por lotes, la salida JSON, el esquema de entrada y los códigos de salida.

El código fuente preparado como 0.7.0 añade el informe de suficiencia separado. Desde una copia de `main`:

```sh
python3 -m morals analyze partial.json --engine kantian --reason
python3 -m morals analyze partial.json --engine rawlsian --require-determined --format json
```

La API de Python es `analyze_sufficiency`; el documento JSON pertenece a la familia versionada `sufficiency`. Informa escaneos finitos, relevancia, razones establecidas e hipotéticas, adquisición, pruebas simbólicas, determinación del perfil y agotamiento del presupuesto, sin producir un consenso ni un veredicto agregado. Los resultados no admitidos, incompletos, desconocidos y fallidos no son veredictos. Objective Morality 0.6.0 fue la última versión publicada antes de 0.7.0; consulta la página de la versión para conocer el estado actual. Consulta la [guía de análisis](https://om.everydayapps.com/dev/guides/analyze/) y la [semántica del análisis](https://om.everydayapps.com/dev/research/analysis-semantics/).

<a id="make-a-case"></a>
## Escribe un caso ético

Prometiste cubrir el turno de biblioteca de una amiga. Una compañera de clase te pide ayuda para estudiar y te vas a ayudarla sin organizar quién cubra el turno. Tu beneficencia y tu fidelidad tiran en direcciones distintas. Guarda el programa completo de abajo como `study_case.py` en la raíz del proyecto, junto a `README.md`, y ejecútalo.

<!-- BEGIN GENERATED: first-case-code -->
```python
# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Run the original library-shift case and save its premises as JSON.

Run this after installing the package (``python3 -m pip install
objective-morality``), or from a checkout where the ``morals`` package is on
the import path.
"""

from pathlib import Path

from morals import (
	Agent,
	AgentType,
	DutyAssessment,
	DutyType,
	MoralContext,
	MoralContextManager,
	MoralEngineRunner,
)

ROOT = Path(__file__).resolve().parent


def build_case() -> MoralContext:
	"""Describe the original promise and the two competing duties."""
	return MoralContext(
		action_description=(
			"I promised to cover a friend's library shift. "
			"I left to help a classmate study, without arranging cover."
		),
		agent=Agent(agent_type=AgentType.FRIEND),
		duty_assessment=DutyAssessment(
			duties_upheld=[DutyType.BENEFICENCE],
			duties_violated=[DutyType.FIDELITY],
		),
	)


def main() -> None:
	"""Run the case, print the Rossian verdict, and save the inputs."""
	case = build_case()
	runner = MoralEngineRunner()
	results = runner.run_engines("library_shift", case)
	print("Rossian:", results["Rossian"]["value_str"])
	print("Comparison group:", results["Rossian"]["core"].name)

	manager = MoralContextManager(ROOT / "moral_data")
	saved = manager.save_context(case, "my_library_shift")
	print("Saved:", Path(saved).relative_to(ROOT))


if __name__ == "__main__":
	main()
```
<!-- END GENERATED: first-case-code -->

```sh
python3 study_case.py
```

Espera estas tres líneas:

<!-- BEGIN GENERATED: first-case-output -->
```text
Rossian: Impermissible
Comparison group: BAD
Saved: moral_data/my_library_shift.json
```
<!-- END GENERATED: first-case-output -->

**¿Por qué es Impermissible (no permisible)?** En el horizonte temporal medio predeterminado, esta implementación da a la beneficencia un peso de 6 y a la fidelidad un peso de 9. Actuar como amiga añade 3 a la fidelidad. El deber violado pesa 12 frente a 6 cumplidos, una diferencia mayor que el margen de incertidumbre del modelo en este caso. Esos pesos son elecciones de quien escribió el software, y puedes cuestionarlos en tu trabajo.

Cambia una premisa —tu amiga te dice que ya no hace falta que cubras su turno— y el veredicto rossiano se convierte en **Permissible (permisible)**, agrupado bajo **GOOD (bueno)**. La [guía para principiantes](https://om.everydayapps.com/es/write-a-case/) completa empieza con dos casos resueltos solo en el navegador y luego recorre la ruta de Python tipado, el JSON guardado y los errores comunes. Para añadir un caso propio, consulta [Añadir un caso](https://om.everydayapps.com/es/guides/add-a-case/).

**Qué significa aquí la reproducibilidad.** Dos preguntas de usuario formuladas de manera distinta pueden evaluarse con el mismo caso guardado. Si el agente reescribe la descripción del caso, habrá cambiado parte de la entrada del motor: el modelo de ética del cuidado (Ethics of Care) lee palabras relacionadas con el cuidado, como help, protect y support. La promesa es más estrecha: la misma entrada completa, configuración del motor y revisión del motor producen los mismos veredictos.

<a id="integrate"></a>
## Integra el motor

Una aplicación está a punto de enviar un informe confidencial de un cliente. Antes de enviarlo, verifica el destinatario contra una lista de acceso autoritativa:

- **Destinatario verificado y autorizado** → apto para el envío.
- **Destinatario conocido como no autorizado** → bloqueado.
- **Destinatario desconocido** → revisión humana.

El motor juzga las premisas estructuradas (el modelo de ética del cuidado también lee palabras relacionadas con el cuidado en la descripción). Para el caso autorizado, el modelo contractualista dice *Permissible* (permisible) y el modelo nietzscheano dice *Slave Good*. Cuando la entrada registra una ruptura de confianza para el informe mal dirigido, esos veredictos pasan a *Impermissible* (no permisible) y *Slave Bad*. El motor no sabe quién está en la lista de acceso; la aplicación aporta ese hecho. El ejemplo usa una pequeña lista de acceso local y una bandeja de salida en memoria: la aplicación busca al destinatario, elige las premisas que puede establecer, ejecuta el motor, aplica la política del proveedor y añade el informe solo cuando la decisión permite el envío.

Un registro de auditoría guardado conserva las premisas, la evidencia de autorización, cada veredicto, la versión del motor y la revisión exacta del código fuente, la versión de la política, el ID de la solicitud, la marca de tiempo aportada por quien llama y la decisión con su motivo. Reproducir el registro compara los veredictos, la decisión de política, la versión del paquete, la revisión del código fuente del motor y la versión de la política. Es una comprobación de reproducibilidad, no una prueba de que el registro nunca se editó: una premisa modificada puede producir el mismo veredicto.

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

| Marco | Pregunta que explora el modelo | Vocabulario de veredictos |
| --- | --- | --- |
| Kantian (kantiano) | ¿Podría todo el mundo actuar según este principio sin contradicción? | Permissible (permisible), Impermissible (no permisible) |
| Utilitarian (utilitarista) | ¿Cuál es el efecto neto sobre el bienestar en el horizonte temporal dado? | Permissible (permisible), Impermissible (no permisible), Neutral (neutral) |
| Aristotelian (aristotélico) | ¿Qué dicen la acción y la disposición del agente sobre su carácter? | Virtuous (virtuoso), Continent (continente), Incontinent (incontinente), Vicious (vicioso) |
| Contractualist (contractualista) | ¿Cómo afecta la acción a la cooperación y a la confianza social? | Permissible (permisible), Impermissible (no permisible) |
| Rossian (rossiano) | ¿Qué deberes cumple la acción y cuáles viola? | Permissible (permisible), Impermissible (no permisible), Conflicting (en conflicto) |
| Nietzschean (nietzscheano) | ¿Cómo expresa la acción poder, virtud o resentimiento? | Master Good (amo bueno), Master Bad (amo malo), Slave Good (esclavo bueno), Slave Bad (esclavo malo) |
| Ethics of Care (ética del cuidado) | ¿Qué necesidades y relaciones apoya o socava la acción? | Caring (cuidador), Uncaring (descuidado), Neutral (neutral) |
| Rawlsian (rawlsiano) | ¿Socava la acción la justicia? Esta implementación usa la caída de la confianza social como indicador indirecto. | Just (justo), Unjust (injusto), Neutral (neutral) |

Comparar estos juicios permite a los estudiantes preguntar dónde convergen tradiciones independientes y dónde divergen sus razones. En la evaluación o el entrenamiento de agentes, una pregunta de usuario formulada de otra manera puede evaluarse con el mismo caso guardado; si el agente reescribe la descripción del caso, habrá cambiado parte de la entrada.

<a id="go-deeper"></a>
## Profundiza

- [Referencia completa del proyecto](https://om.everydayapps.com/es/reference/) — cada archivo, clase, campo, enumeración, regla de motor, campo JSON, script y limitación.
- [Añadir un caso](https://om.everydayapps.com/es/guides/add-a-case/) — un ejemplo mínimo, un ejemplo completamente especificado y la ruta de solo JSON.
- [Añadir un marco](https://om.everydayapps.com/es/guides/add-a-framework/) — implementa y registra un motor nuevo.
- [Explora los casos](https://om.everydayapps.com/es/cases/) — comparaciones curadas con premisas que puedes inspeccionar.
- [Hoja de ruta](https://om.everydayapps.com/es/roadmap/) — lo hecho, lo próximo y lo que el proyecto no hará.
- [Paquete en PyPI](https://pypi.org/project/objective-morality/) — instala el paquete publicado e inspecciona sus metadatos.
- [Registro de cambios](https://github.com/mthomason/ObjectiveMorality/blob/main/CHANGELOG.md) — la última versión publicada 0.6.0 y el registro preparado de 0.7.0.
- [Contribuir](https://om.everydayapps.com/es/contributing/) — configuración, estándares y cómo añadir un caso o un motor.

<a id="authorship"></a>
## Autoría

El motor y la documentación original fueron **escritos a mano, con cariño, por [Michael Thomason](https://github.com/mthomason)**. Las actualizaciones recientes se desarrollan con agentes de programación con IA bajo su revisión. Los juicios morales, la selección de casos y la decisión de publicar siguen siendo decisiones humanas.

<a id="license"></a>
## Licencia

Las versiones actuales y futuras están licenciadas bajo la [Licencia MIT](../LICENSE). Las revisiones anteriores, hasta el commit `26b824a`, se dedicaron al dominio público bajo la Unlicense y siguen disponibles bajo esos términos; esa dedicación no se revoca. El texto histórico de la Unlicense se conserva en Git en el [commit 26b824a](https://github.com/mthomason/ObjectiveMorality/blob/26b824a42cd8cf14f9b54a8595b701c71b0263f0/LICENSE). El aviso MIT nombra a Michael Thomason como titular de los derechos de autor. La [página de licencia](https://om.everydayapps.com/es/license/) explica la historia en lenguaje sencillo.

Se agradecen los informes de problemas y las solicitudes de incorporación.
