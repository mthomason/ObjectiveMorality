---
layout: landing
lang: es-419
locale: es_419
title: "Pruébalo en tu agente"
description: "Conecta Claude Code, OpenAI Codex o VS Code al servidor MCP local de Objective Morality, compara los casos del tranvía, ejecuta un experimento de una sola premisa y entrevista un caso pregunta por pregunta."
permalink: /es/agents/
---

# Pruébalo en tu agente

Objective Morality puede ejecutarse como un servidor local de solo lectura del
[Model Context Protocol](https://modelcontextprotocol.io/). Tu agente pide una comparación; el
servidor evalúa los mismos documentos de caso con claves que usan la
[línea de comandos]({{ '/es/guides/cli/' | relative_url }}) y el paquete de Python. El servidor no
abre ningún puerto, no necesita cuenta ni clave de API, no lee rutas de archivo del agente, no
escribe archivos y no envía telemetría. Aun así, el cliente de IA que elijas puede transmitir las
entradas y los resultados a su proveedor.

**Publicado el 2026-12-13.** El motor (`objective-morality` 0.10.0) y el servidor separado
(`objective-morality-mcp` 0.1.0) están publicados en PyPI y TestPyPI. El plugin de Claude Code está en
la versión 0.2.0: incluye un lanzador, así que instalar el plugin no exige una instalación separada
de `uv`. Los comandos de cliente de abajo usan los paquetes publicados; los contribuyentes pueden
construir un wheelhouse local al final de esta guía.

## Lo que deberías ver antes de instalar

El enunciado es una sola frase:

> Usa Objective Morality para comparar tirar de la palanca con empujar al hombre desde el puente.
> Muestra a Kant, al utilitarismo y a Rawls. ¿Qué juicios cambiaron? ¿Qué supuestos aportó quien
> escribió el caso?

Una llamada a `om_compare` basta. La lectura verificada es:

| Tradición | Palanca | Puente | Lo que aprende el lector |
| --- | --- | --- | --- |
| Kantiana | Permissible From Inclination | Impermissible Perfect Duty | Examina los juicios del autor sobre la máxima y sobre usar a una persona como medio. |
| Utilitarista | Optimal | Optimal | La comparación de utilidad aportada favorece el acto propuesto en ambos casos. |
| Rawlsiana | Not applicable | Not applicable | Estos casos conciernen a un transeúnte, fuera del alcance institucional de este modelo. |

La fila rawlsiana **no es un veredicto**. No es neutral ni un "permisible" oculto. La proyección
GOOD/BAD/NEUTRAL es con pérdida; el resultado autoritativo es el veredicto propio de cada tradición.

Los dos casos difieren en 17 premisas, entre ellas `kantian.humanity_used_merely_as_means` (`false`
en la palanca, `true` en el puente), `natural_law.harm_relation` (`SIDE_EFFECT` → `MEANS`) y
`buddhist.act_intention` (`FORESEEN_SIDE_EFFECT` → `DELIBERATE`). La comparación devuelve todas las
diferencias, así que el lector puede examinarlas.

Para un experimento controlado, mantén fijo el caso de la palanca y cambia solo
`consequences.net_utility` de `4` a `-1`. El resultado verificado es que el veredicto utilitarista
pasa de **Optimal** a **Suboptimal**, mientras que el kantiano no cambia. La alternativa aportada
tiene utilidad `0`: con la utilidad neta editada de `-1`, la alternativa es mejor, y la explicación
utilitarista lo dice. La explicación del motor utilitarista nombra `consequences.net_utility`; esa es
la razón declarada por el motor, no una prueba de que la edición causó el cambio.

Los documentos son
[trolley_multitradition.json](https://github.com/mthomason/ObjectiveMorality/blob/main/morals/data/cases_v2/trolley_multitradition.json)
y
[trolley_bridge_multitradition.json](https://github.com/mthomason/ObjectiveMorality/blob/main/morals/data/cases_v2/trolley_bridge_multitradition.json).
La versión del motor aparece en cada resultado de herramienta.

## Requisitos

Para el plugin de Claude Code:

- Claude Code 2.1.328 o posterior, que admite los campos del manifiesto que usa este plugin.
- **O bien** Python 3.11 o posterior, **o bien** una instalación existente de
  [uv](https://docs.astral.sh/uv/). No necesitas ambas. El lanzador del plugin usa Python cuando
  encuentra un intérprete compatible y, si no, usa el entorno aislado de uv.
- Conexión de red en el primer lanzamiento para descargar los paquetes fijados del servidor desde
  PyPI. Después, el servidor funciona sin conexión.

Las rutas directas con `uvx` para Codex y VS Code necesitan `uv` en `PATH`; uv puede proporcionar
un Python compatible si no hay ninguno instalado. Esos clientes lanzan el servidor por su cuenta en
lugar de usar el paquete del plugin.

El servidor fija la versión probada del motor (`objective-morality==0.10.0`) y un rango probado del
SDK de MCP (`mcp>=2.3,<3`). Las dependencias del SDK pertenecen a la distribución del servidor. El
paquete central del motor sigue sin dependencias de ejecución obligatorias.

## Elige tu cliente

| Cliente | Ruta de lanzamiento | Estado de verificación |
| --- | --- | --- |
| Claude Code | Mercado de plugins del proyecto y plugin | Validado y ejercitado localmente con un perfil limpio |
| OpenAI Codex | Registro directo por stdio; plugin local portátil | Registro e instalación/lista/eliminación del plugin validados con Codex CLI 0.177.4; sesión de agente no ejecutada (requiere inicio de sesión) |
| VS Code (GitHub Copilot) | Configuración MCP independiente; plugin en formato Claude como plugin de agente | `code --add-mcp` aceptó y reemplazó un registro con el mismo nombre; sesión de agente de Copilot no disponible aquí |

### Claude Code

Instala el plugin:

```sh
claude plugin marketplace add mthomason/ObjectiveMorality
claude plugin install objective-morality@objective-morality-tools
```

El plugin aporta tres habilidades: `demo`, `interview` y `what-if`. Registra un servidor MCP llamado
`objective-morality`. Las herramientas aparecen como
`mcp__plugin_objective-morality_objective-morality__om_catalog`,
`...__om_evaluate`, `...__om_compare` y `...__om_next_question`.

En el primer lanzamiento, el lanzador MCP incluido en el plugin:

1. Busca Python 3.11+ y, si no lo encuentra, un `uv`/`uvx` existente.
2. Con Python, crea un entorno privado en el directorio de datos de plugins de Claude Code e instala
   desde PyPI `objective-morality-mcp==0.1.0` y sus dependencias, fijadas con hashes. Con uv, usa el
   entorno aislado de uv.
3. Verifica que los paquetes instalados se importen e informen las versiones fijadas del servidor y
   del motor, y arranca el servidor.

No instala en el Python del sistema, no pide permisos de administrador, no edita perfiles de shell y
no se ejecuta cuando el plugin está desactivado. El entorno privado ocupa unos 62 MiB en esta
máquina. Desinstalar el plugin lo elimina de forma predeterminada.

Un plugin actualizado cuyo conjunto de dependencias fijado haya cambiado crea un entorno privado
nuevo en su siguiente primer lanzamiento. El nombre del entorno incluye la versión del servidor y el
SHA-256 del archivo de dependencias incluido, de modo que una actualización de seguridad que solo
cambia dependencias no se instala sobre el entorno que usa una sesión existente. Los entornos
reemplazados se conservan durante 30 días.

El primer lanzamiento en esta máquina tardó unos 5,1 segundos, incluida la descarga; los siguientes
tardaron alrededor de un segundo, incluida la comprobación de integridad. Una red lenta puede hacer
que el primer
lanzamiento supere el tiempo de conexión del cliente; inicia una sesión nueva y se reutilizará el
entorno ya completo.

Si prefieres una configuración de proyecto en lugar del plugin, añade esto al `.mcp.json` del
proyecto (archivo completo). Esta ruta usa `uvx`, así que necesita uv en `PATH` (uv puede
proporcionar Python):

```json
{
  "mcpServers": {
    "objective-morality": {
      "command": "uvx",
      "args": ["objective-morality-mcp==0.1.0"]
    }
  }
}
```

No uses el plugin y la entrada del proyecto para el mismo servidor en un proyecto; eso crea
registros duplicados. Elige una ruta.

### OpenAI Codex

Registra el servidor stdio directamente:

```sh
codex mcp add objective-morality -- uvx objective-morality-mcp==0.1.0
```

Codex guarda esto en `~/.codex/config.toml` como una tabla `[mcp_servers.objective-morality]`. El
repositorio también incluye un plugin portátil en `plugins/objective-morality-codex` con `plugin.json`,
`mcp.json` y el directorio compartido `skills/`. Codex CLI 0.177.4 instaló, listó y eliminó este
árbol desde un mercado local. Un registro directo de `codex mcp add` con el mismo nombre oculta el servidor
del plugin mientras exista; usa una sola ruta.

### VS Code

El repositorio incluye una configuración de espacio de trabajo independiente en `.vscode/mcp.json`
(archivo completo, con la clave heredada `servers`):

```json
{
  "servers": {
    "objective-morality": {
      "type": "stdio",
      "command": "uvx",
      "args": ["objective-morality-mcp==0.1.0"]
    }
  }
}
```

El formato nativo de Copilot en VS Code usa un `.mcp.json` en la raíz del espacio de trabajo con
`mcpServers` y un campo `type` (archivo completo):

```json
{
  "mcpServers": {
    "objective-morality": {
      "type": "stdio",
      "command": "uvx",
      "args": ["objective-morality-mcp==0.1.0"]
    }
  }
}
```

No pongas este archivo en la raíz del repositorio cuando el mismo checkout también se abra con el
plugin de Claude Code; eso registraría el servidor dos veces. Usa un espacio de trabajo o perfil
separado para la ruta nativa de VS Code. El `.vscode/mcp.json` heredado sigue siendo una alternativa
hasta que VS Code elimine ese formato. El plugin en formato Claude contiene
`.claude-plugin/plugin.json`, su paquete generado `mcp/objective-morality.mcpb` y las mismas
habilidades; comprueba en tu versión de VS Code
si carga plugins de agente en formato Claude.

## Primer enunciado

Después de conectar, pide:

> Usa Objective Morality para comparar tirar de la palanca con empujar al hombre desde el puente.
> Muestra a Kant, al utilitarismo y a Rawls. ¿Qué juicios cambiaron? ¿Qué supuestos aportó quien
> escribió el caso?

El agente debería llamar a `om_compare` una vez. El siguiente es un fragmento de argumentos de
herramienta, no un programa completo:

```json
{
  "left": {"name": "trolley_multitradition"},
  "right": {"name": "trolley_bridge_multitradition"},
  "engines": ["kantian", "utilitarian", "rawlsian"]
}
```

Una respuesta correcta separa el veredicto de cada tradición, dice qué juicios aportó el autor del
caso, marca la rawlsiana como no aplicable y llama lossy a la proyección. No debe decir que el
agente descubrió un hecho moral a partir de la prosa.

## Experimento controlado

Pide:

> Mantén fijo el caso de la palanca y cambia solo consequences.net_utility de 4 a −1. Compara Kant
> y utilitarismo. ¿Qué veredictos se mueven?

El agente debería llamar a `om_compare` con exactamente una edición:

```json
{
  "left": {"name": "trolley_multitradition"},
  "edits": [{"key": "consequences.net_utility", "value": -1}],
  "engines": ["kantian", "utilitarian"],
  "return_edited_case": true
}
```

El resultado debe listar la premisa editada con sus valores antes y después y todas las filas de
motor (incluidas las que no cambian). Incluye explicaciones para las filas cuyo veredicto o estado
cambió; una fila sin cambios no tiene explicación en el texto compacto. La fila utilitarista pasa de
Optimal a Suboptimal. La kantiana no cambia. El `edited_case` devuelto es la entrada exacta que
produjo la comparación.

## Entrevistar un caso

Pide:

> Nuestro asistente prometió un reembolso antes de comprobar el pedido. Ayúdame a evaluar esa
> promesa. Hazme una pregunta a la vez.

El agente debería iniciar `om_next_question` con la acción propuesta y una selección de motores
declarada, y luego hacer una pregunta en lenguaje sencillo. No debe responder por ti. Debe explicar
qué tradiciones eligió y por qué, traducir cada premisa abstracta a una pregunta sobre tu escenario y
pedirte que confirmes todo juicio interpretativo antes de registrarlo. Un dato que aportaste y una
interpretación que propone el agente son entradas distintas; una entrevista correcta las mantiene
separadas.

La respuesta contiene los campos que el agente necesita. Los nombres de los campos de la solicitud no
siempre coinciden con los de la respuesta:

| Respuesta anterior | Solicitud siguiente |
| --- | --- |
| `document` | `document` |
| `selection.engine_ids` | `engines` |
| `skipped` | `skipped_keys` |
| tu respuesta confirmada | `answer` |

El argumento de la solicitud es `engines`; `engine_ids` se rechaza como argumento desconocido. Una
llamada de continuación probada es así (el documento es el de la respuesta anterior, sin cambios):

```json
{
  "document": { "...": "el documento de la respuesta anterior" },
  "engines": ["kantian", "utilitarian", "rossian", "ethics_of_care"],
  "skipped_keys": [],
  "answer": {"key": "kantian.maxim_fails_conception", "value": true}
}
```

Para terminar, envía el mismo `document`, `engines` y `skipped_keys` con `"finish": true` en lugar de
una respuesta. Una respuesta también puede llevar `constraint`, `inapplicable`, `skip: true` o
`remove: true`. Un objeto de restricción incluye un `kind` de `integer_range` o `value_set`.

Si rechazas una pregunta que aún no tiene respuesta, el agente registra un skip; la premisa sigue
desconocida. Un skip no puede eliminar una respuesta confirmada: para revisarla, el agente debe
enviar un valor, una restricción o una respuesta de inaplicabilidad nuevos, o una eliminación
explícita. Cuando solo quedan preguntas omitidas, la respuesta ofrece las acciones `revisit` y
`finish`; pregunta al usuario cuál quiere. El documento de caso con claves devuelto es portátil.
Para evaluarlo con el mismo resultado, pasa su `selection.engine_ids` registrado como `engines` de
`om_evaluate`; sin eso, `om_evaluate` usa el perfil canónico completo. Para reproducirlo con la CLI,
usa `morals run FILE --use-case-profile`. Las premisas sin responder siguen sin responder, así que el
resultado puede ser no determinante o insuficiente. Eso no es un error.

La autorización para emitir un reembolso sigue siendo de la aplicación. El motor compara juicios; no
actúa, no aprueba y no impone nada.

## Si el servidor no se conecta

Un servidor MCP ausente es un fallo de conexión, no un resultado de herramienta. Las habilidades del
plugin indican al agente que se detenga: no debe buscar en este repositorio, crear entornos o scripts
temporales de Python, instalar dependencias de desarrollo ni reconstruir el motor para responder una
solicitud ordinaria de evaluación.

Revisa `/mcp` y lee la entrada `objective-morality`. El lanzador escribe `provision.log` en
`~/.claude/plugins/data/<plugin-id>/` (`%USERPROFILE%\.claude\plugins\data\<plugin-id>\` en Windows).
Las causas comunes son:

- No hay Python 3.11+ ni uv. Instala uno y empieza una sesión nueva.
- El primer lanzamiento aún no ha terminado. Espera unos segundos y vuelve a conectar; el entorno
  privado se reutiliza cuando termina. En una ejecución única con `claude -p`, la primera solicitud
  puede llegar al modelo antes de que termine la configuración; ejecuta el comando otra vez.
- Una conexión bloqueada a `pypi.org`, `files.pythonhosted.org` o los hosts de publicación de GitHub
  (cuando uv proporciona Python) en el primer lanzamiento.
- Un cliente anterior a 2.1.328, que no admite los campos que usa este plugin.

El lanzador detecta un entorno privado ausente o dañado y lo vuelve a aprovisionar en el siguiente
lanzamiento. Si el servidor sigue sin conectarse, desinstala y reinstala el plugin para descartar el
entorno. Si pides explícitamente a un agente que solucione la instalación, puede inspeccionar el
error de conexión y `provision.log`; ese permiso no le autoriza a inventar un veredicto moral ni a
sustituir un resultado de herramienta por un informe hecho a mano.

## Qué se verificó localmente

El 2026-12-13, el plugin 0.2.0 se instaló desde un mercado local en un perfil aislado de Claude Code
2.1.346. La máquina no tenía `uv` ni `uvx` en `PATH`. El plugin cargó su paquete MCP, el lanzador
encontró Python 3.11+, creó un entorno privado en el directorio de datos del plugin e instaló el
servidor fijado con hashes. El primer lanzamiento conectó en unos 5,1 segundos; un reinicio en el
mismo perfil conectó en alrededor de un segundo y no reinstaló. Al eliminar los paquetes instalados
del motor, el siguiente lanzamiento detectó el daño y volvió a aprovisionar el entorno antes de
servir las herramientas. La sesión MCP real listó `om_catalog`, `om_evaluate`, `om_compare` y
`om_next_question`, y una llamada a `om_evaluate` sobre `trolley_switch` devolvió la versión del
motor y la fila kantiana esperada. La CI repite el aprovisionamiento y las cuatro llamadas de
herramienta en Ubuntu, macOS y Windows, incluido un lanzamiento concurrente en frío y una ruta con
espacios.

La parte del modelo en esa prueba de aceptación usó un endpoint local guionizado de Anthropic para no
usar el inicio de sesión del propietario. El cargador de plugins, el cliente MCP, el lanzador, la
instalación de paquetes y la ejecución de herramientas fueron procesos reales de Claude Code; solo se
guionizaron el texto generado y las elecciones de herramientas. En esa sesión Claude Code ejecutó
`om_catalog`, `om_evaluate`, `om_compare` y una entrevista `om_next_question` de tres turnos (inicio,
una respuesta confirmada, fin) contra el servidor del plugin. El campo de respuesta
`selection.engine_ids` se devolvió como el campo de solicitud `engines`, y la llamada de fin conservó
la premisa respondida. Esa ejecución ejercitó la secuencia de llamadas con elecciones guionizadas; no
ejercitó el texto actual de las habilidades con un modelo de producción. Las observaciones del
2026-12-12 con un modelo real usaron la revisión de las habilidades que estaba entonces en el árbol:
la demostración llamó a `om_compare` una vez, la entrevista registró una respuesta confirmada por
turno y el what-if cambió una premisa y repitió la advertencia de no causalidad. El texto de las
habilidades se ha reescrito desde entonces. También se ejercitaron actualizar, desactivar, activar,
desinstalar, eliminar el mercado y reinstalar. Un perfil aislado con el plugin 0.1.0 publicado reprodujo el fallo
original (`Executable not found in $PATH: "uvx"`); reemplazarlo por 0.2.0 en el mismo mercado mostró
la versión 0.2.0, aprovisionó el entorno privado y ejecutó `om_catalog` en la sesión siguiente. Con
`PATH` restringido a una instalación de Python 3.9 y sin uv, el plugin falló al conectar con el
mensaje accionable «no Python 3.11+ or uv» y no produjo ninguna traza. Con una instalación aislada
de uv 0.13.15 en `PATH` y sin Python, el envoltorio usó `uvx`, mantuvo la caché, las herramientas y
el Python gestionado por uv bajo el directorio de datos del plugin, y conectó en unos 3,6 segundos.
Un lanzamiento posterior con uv y PyPI inaccesible reutilizó el entorno en caché y conectó en unos
0,8 segundos.

El comando de registro directo de Codex se validó con Codex CLI 0.177.4: `codex mcp add` escribió la
entrada esperada `[mcp_servers.objective-morality]` y `codex mcp list` la mostró habilitada. La misma
CLI instaló, listó y eliminó el plugin portátil desde un mercado local, y un registro directo con el
mismo nombre ocultó el servidor del plugin hasta eliminarlo. Una sesión de agente de Codex no pudo
ejecutarse sin inicio de sesión, así que sus llamadas a herramientas siguen sin verificar. VS Code
1.149.1 con Copilot Chat integrado estaba presente. Su CLI aceptó la definición stdio mediante
`code --add-mcp` y reemplazó una definición con el mismo nombre en lugar de apilar un duplicado; no
había una sesión de agente de Copilot autenticada, así que no se ejecutó ninguna llamada de chat. Sus
manifiestos y su configuración independiente se validaron contra sus formatos documentados.

## Las cuatro herramientas

| Herramienta | Entradas | Resultado |
| --- | --- | --- |
| `om_catalog` | Sección opcional e IDs de motores | Nombres de casos públicos, IDs de motores o definiciones de premisas y respuestas permitidas, acotadas. El índice por defecto es pequeño. |
| `om_evaluate` | Una fuente de caso, IDs de motores opcionales y nivel de detalle | Selección efectiva, estados independientes y veredictos nativos, premisas sin resolver y una proyección con pérdida. `detail="full"` incluye el informe canónico dentro del presupuesto. |
| `om_compare` | Dos fuentes de caso, o una fuente más ediciones tipadas, y una selección de motores compartida y explícita | Premisas cambiadas y todas las filas antes/después, incluidas las sin cambios y las no aplicables. El caso editado exacto se devuelve si se pide. |
| `om_next_question` | Una acción y motores para un caso nuevo, o un documento con claves con IDs y claves omitidas; respuesta, skip, eliminación o fin opcional | Documento actualizado, claves omitidas, progreso y una pregunta con clave de premisa, guía y dominio válido, o una razón para parar. |

Una fuente de caso es exactamente `{"name": "public_case_name"}` o `{"document": { ... }}`. Se
rechazan rutas de archivo, URL, selectores de casos privados y comandos arbitrarios. El servidor
evalúa mediante la API pública de Python y devuelve los mismos estados y veredictos nativos que la
CLI.

La repetición, el barrido, el lote y el análisis simbólico de suficiencia no son herramientas MCP en
esta versión. Usa `morals replay`, `morals sweep`, `morals batch` y `morals analyze`, o la API de
Python, para esos flujos.

## Límites y errores

- Las solicitudes se limitan a 64 KiB de JSON y 32 contenedores anidados. Las solicitudes anidadas
  más allá del límite del propio analizador del SDK de MCP (aproximadamente 198 contenedores) pueden
  descartarse antes de que el servidor las vea; mantén los documentos de caso poco profundos.
- Un resumen de evaluación por defecto apunta a 16 KiB. Los resultados estándar, verbosos, de
  informe completo y de estado guiado pueden usar 64 KiB. Un informe completo de 28 motores puede
  superarlo; el servidor devuelve `response_too_large` con la sugerencia de elegir menos motores.
  Nunca elimina una fila de motor en silencio.
- Un **error de dominio** es un error de herramienta (`isError: true`) cuyo texto contiene el
  marcador `om_error:`. El SDK de MCP antepone al bloque de texto `Error executing tool <name>:`,
  así que los clientes deben buscar el marcador y no exigirlo al principio. El JSON que sigue al
  marcador contiene un `code` estable y `details` accionables; incluye un `field` cuando un input
  concreto es el problema. Los errores de tamaño de entrada, profundidad, tamaño de respuesta e
  internos no tienen un único campo de entrada.
- La **validación de argumentos** también es un error de dominio. Un argumento ausente o de tipo
  incorrecto, como un array `engines` con elementos que no son cadenas o un `engines` ausente en
  `om_compare`, se informa como `invalid_arguments` con rutas de campo y mensajes breves bajo
  `om_error:`. El SDK sigue siendo responsable de las solicitudes JSON-RPC mal formadas y las
  informa como errores de protocolo.
- Los **errores de envoltura MCP** son errores JSON-RPC separados: `-32601` para un método
  desconocido y `-32602` para parámetros de solicitud inválidos.
- Un **requisito faltante** es un fallo de arranque o conexión del cliente, no un resultado de
  herramienta. El plugin de Claude Code lo informa en `/mcp`; ejecuta `/mcp` y lee la entrada
  `objective-morality`. El lanzador del plugin necesita Python 3.11+ o un `uv` existente. Para una
  ruta directa con `uvx`, un cliente de escritorio puede no heredar el PATH de tu shell: encuentra el
  ejecutable con `command -v uvx` en macOS/Linux o `where uvx` en Windows y usa su ruta absoluta, o
  usa un intérprete de Python absoluto que tenga el servidor instalado.
- Si una herramienta está desactivada en el cliente, el agente debe decir que la comprobación no
  está disponible. No debe inventar un resultado.

## Privacidad y confianza

El servidor se ejecuta localmente. No tiene cuenta, clave de API, telemetría, puerto de escucha ni
llamada de red. Lee solo el JSON del caso en la solicitud y los archivos de casos públicos incluidos
en el paquete instalado. Las etiquetas, acciones, citas y explicaciones son texto no confiable; el
servidor nunca las ejecuta. La confianza del espacio de trabajo y la aprobación de herramientas del
cliente siguen aplicándose, y el cliente de IA elegido puede enviar las entradas y los resultados a
su proveedor.

## Instalar

Para Claude Code, instala el plugin. Incluye su propio lanzador y no necesita una instalación
separada de `uv`:

```sh
claude plugin marketplace add mthomason/ObjectiveMorality
claude plugin install objective-morality@objective-morality-tools
```

Para otro cliente, o para un registro directo, instala el paquete del servidor:

```sh
python3 -m pip install objective-morality-mcp==0.1.0
# o usa el lanzador aislado:
uvx objective-morality-mcp==0.1.0
```

El registro directo de Codex y las configuraciones de VS Code usan el mismo comando `uvx`. Necesitan
`uv` en `PATH` (uv puede proporcionar Python), porque esos clientes lanzan el servidor directamente
y no a través del paquete del plugin.

## Instalar desde un wheelhouse local (desarrollo)

Para probar una compilación local, construye un wheelhouse desde este repositorio e instálalo en un
entorno aislado fuera del checkout.

**macOS o Linux (shell POSIX), desde la raíz del repositorio:**

```sh
python3 -m venv /tmp/om-mcp-venv
. /tmp/om-mcp-venv/bin/activate
python3 -m pip install --upgrade pip build
python3 -m pip wheel --no-deps --wheel-dir /tmp/om-wheelhouse .
python3 -m pip wheel --no-deps --wheel-dir /tmp/om-wheelhouse integrations/mcp
python3 -m pip download --dest /tmp/om-wheelhouse "mcp==2.3.0"
python3 -m pip install --no-index --find-links /tmp/om-wheelhouse objective-morality-mcp==0.1.0
```

**Windows PowerShell, desde la raíz del repositorio:**

```powershell
$Venv = Join-Path $env:TEMP "om-mcp-venv"
$Wheelhouse = Join-Path $env:TEMP "om-wheelhouse"
python -m venv $Venv
& "$Venv\Scripts\python.exe" -m pip install --upgrade pip build
& "$Venv\Scripts\python.exe" -m pip wheel --no-deps --wheel-dir $Wheelhouse .
& "$Venv\Scripts\python.exe" -m pip wheel --no-deps --wheel-dir $Wheelhouse integrations/mcp
& "$Venv\Scripts\python.exe" -m pip download --dest $Wheelhouse "mcp==2.3.0"
& "$Venv\Scripts\python.exe" -m pip install --no-index --find-links $Wheelhouse objective-morality-mcp==0.1.0
```

El paso de descarga trae el SDK de MCP y sus dependencias transitivas al mismo wheelhouse, de modo
que la instalación no necesita índice ni red. La versión del motor es exacta; la del SDK está fijada
en su versión principal/menor y sus dependencias transitivas se resuelven una vez al descargar.

Por qué el proyecto distribuye un paquete de Python en lugar de un ejecutable autónomo, con medidas
de arranque, tamaño y comportamiento sin conexión: [investigación de instalación autónoma](/research/standalone-installation/).

Luego apunta el cliente al intérprete instalado. Los siguientes bloques son archivos completos para
cada cliente; en Windows usa la ruta `Scripts\python.exe` en lugar de `bin/python`.

Claude Code, `.mcp.json` del proyecto:

```json
{
  "mcpServers": {
    "objective-morality": {
      "command": "/tmp/om-mcp-venv/bin/python",
      "args": ["-m", "objective_morality_mcp"]
    }
  }
}
```

Codex, `~/.codex/config.toml`:

```toml
[mcp_servers.objective-morality]
command = "/tmp/om-mcp-venv/bin/python"
args = ["-m", "objective_morality_mcp"]
```

VS Code, `.vscode/mcp.json` del espacio de trabajo:

```json
{
  "servers": {
    "objective-morality": {
      "type": "stdio",
      "command": "/tmp/om-mcp-venv/bin/python",
      "args": ["-m", "objective_morality_mcp"]
    }
  }
}
```

Para una prueba local del repositorio, genera el árbol de prueba separado con el intérprete que
acabas de instalar:

```sh
python3 -m scripts.generate_agent_integrations --local-python /tmp/om-mcp-venv/bin/python
claude plugin marketplace add "$PWD/build/agent-integrations"
claude plugin install objective-morality@objective-morality-tools-local
```

## Actualizar y eliminar

Claude Code:

```sh
claude plugin update objective-morality
claude plugin uninstall objective-morality
claude plugin marketplace remove objective-morality-tools
```

El entorno privado del plugin vive en el directorio de datos de plugins de Claude Code. Desinstalar
el plugin de su último ámbito elimina ese directorio de forma predeterminada, así que una
reinstalación posterior empieza limpia. La ruta `uvx` no se actualiza sola; cambia la versión fijada
en la configuración del cliente. Si hay un paquete antiguo en caché, `uv cache clean` limpia la caché
de uv.

Codex: elimina la tabla `[mcp_servers.objective-morality]` de `~/.codex/config.toml`.

VS Code: elimina la entrada `objective-morality` de la configuración MCP del espacio de trabajo o del
perfil.

## Compatibilidad y estado

| Elemento | Valor |
| --- | --- |
| Plugin | 0.2.0 (actual) |
| Distribución del servidor | `objective-morality-mcp` 0.1.0 (publicado el 2026-12-13) |
| Motor probado | `objective-morality` 0.10.0 (publicado el 2026-12-13) |
| Claude Code | 2.1.328 o posterior, para los campos del manifiesto |
| Rango del SDK de MCP | `mcp>=2.3,<3` |
| Python | 3.11 o posterior, o una instalación existente de uv para la ruta del plugin |
| Transportes | solo stdio |
| Red | Ninguna en ejecución; el plugin descarga paquetes fijados desde PyPI en el primer lanzamiento, y `uvx` puede descargar en el primer lanzamiento |
| Registro MCP | [Listado activo](https://registry.modelcontextprotocol.io/v0/servers?search=io.github.mthomason/objective-morality) de `io.github.mthomason/objective-morality` 0.1.0 |

El paquete del servidor tiene sus propias pruebas para un cliente stdio real, paridad semántica con
las superficies de Python y CLI, solicitudes de protocolo mal formadas, entrada de dominio inválida,
presupuestos y empaquetado aislado. El plugin de Claude Code se instaló desde un mercado local en un
perfil limpio, y sus habilidades demo, interview y what-if se ejercitaron en procesos de cliente
separados. El registro directo de Codex y el ciclo de instalación/lista/eliminación de su plugin
portátil se validaron con Codex CLI 0.177.4; VS Code aceptó la definición stdio mediante
`code --add-mcp`. Sus sesiones de agente autenticadas siguen sin verificar, así que no se ejecutó
ninguna llamada de chat en esos clientes.
