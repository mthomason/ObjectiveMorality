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

**Preparación de la versión (2026-12-13).** La distribución del servidor
(`objective-morality-mcp` 0.1.0) y el motor (`objective-morality` 0.10.0) están preparados para
publicación, pero **aún no se han publicado** en PyPI, TestPyPI ni el registro MCP. La versión
publicada actual del núcleo sigue siendo 0.9.1. Los comandos de cliente de abajo usan el paquete
`uvx` posterior a la publicación; hasta entonces, usa la ruta local de
[Instalar antes de la publicación](#instalar-antes-de-la-publicación-wheelhouse-local).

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

- Python 3.11 o posterior.
- [uv](https://docs.astral.sh/uv/) (que proporciona `uvx`) o un entorno de Python con el servidor
  instalado.
- Un cliente compatible: Claude Code, OpenAI Codex o VS Code con un agente capaz de usar MCP.

El servidor fija la versión probada del motor (`objective-morality==0.10.0`) y un rango probado del
SDK de MCP (`mcp>=2.3,<3`). Las dependencias del SDK pertenecen a la distribución del servidor. El
paquete central del motor sigue sin dependencias de ejecución obligatorias.

## Elige tu cliente

| Cliente | Ruta de lanzamiento | Estado en esta preparación de versión |
| --- | --- | --- |
| Claude Code | Mercado de plugins del proyecto y plugin | Validado y ejercitado localmente con un perfil limpio |
| OpenAI Codex | Registro directo por stdio; plugin local portátil | Registro e instalación/lista/eliminación del plugin validados con Codex CLI 0.177.4; sesión de agente no ejecutada (requiere inicio de sesión) |
| VS Code (GitHub Copilot) | Configuración MCP independiente; plugin en formato Claude como plugin de agente | `code --add-mcp` aceptó y reemplazó un registro con el mismo nombre; sesión de agente de Copilot no disponible aquí |

### Claude Code

Cuando el paquete del servidor esté publicado:

```sh
claude plugin marketplace add mthomason/ObjectiveMorality
claude plugin install objective-morality@objective-morality-tools
```

El plugin aporta tres habilidades: `demo`, `interview` y `what-if`. Registra un servidor MCP llamado
`objective-morality`. Las herramientas aparecen como
`mcp__plugin_objective-morality_objective-morality__om_catalog`,
`...__om_evaluate`, `...__om_compare` y `...__om_next_question`.

Si prefieres una configuración de proyecto en lugar del plugin, añade esto al `.mcp.json` del
proyecto (archivo completo):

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
árbol desde un mercado local; el lanzamiento con `uvx` sigue siendo una vista previa hasta que se
publique el servidor. Un registro directo de `codex mcp add` con el mismo nombre oculta el servidor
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
`.claude-plugin/plugin.json`, `.mcp.json` y las mismas habilidades; comprueba en tu versión de VS Code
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
declarada, y luego hacer una pregunta en lenguaje sencillo. No debe responder por ti. Si rechazas
una pregunta que aún no tiene respuesta, el agente registra un skip; la premisa sigue desconocida. Un
skip no puede eliminar una respuesta confirmada: para revisarla, el agente debe enviar un valor, una
restricción o una respuesta de inaplicabilidad nuevos, o una eliminación explícita. Cuando solo
quedan preguntas omitidas, el servidor pregunta si quieres revisar una o terminar. El documento de
caso con claves devuelto es portátil: la aplicación puede guardarlo, ejecutar `om_evaluate` o
reproducirlo con la CLI.

La autorización para emitir un reembolso sigue siendo de la aplicación. El motor compara juicios; no
actúa, no aprueba y no impone nada.

## Qué se verificó localmente

El 2026-12-12, el plugin se instaló desde un mercado local en un perfil limpio de Claude Code
2.1.346. El enunciado de demostración llamó a `om_compare` una vez y reportó los tres veredictos
esperados. La habilidad de entrevista hizo una pregunta, registró una respuesta confirmada en un
segundo proceso y pidió la siguiente; no respondió por el usuario. La habilidad what-if cambió solo
`consequences.net_utility` de `4` a `-1`, reportó Utilitarian Optimal → Suboptimal y un veredicto
kantiano sin cambios, y repitió la advertencia de no causalidad. Actualizar, desactivar, activar,
desinstalar, eliminar el mercado y reinstalar funcionaron; la desinstalación no dejó ningún registro
MCP activo. Un `.mcp.json` de proyecto con el mismo nombre ocultó el registro del plugin mientras
existía, y eliminarlo restauró el plugin; no hubo ejecución duplicada de herramientas. Son
observaciones reales del cliente, distintas de las pruebas de protocolo que se ejecutan sin un
modelo.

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
  herramienta. Un cliente de escritorio puede no heredar el PATH de tu shell. Encuentra el ejecutable
  con `command -v uvx` en macOS/Linux o `where uvx` en Windows, y usa su ruta absoluta, o usa un
  intérprete de Python absoluto que tenga el servidor instalado.
- Si una herramienta está desactivada en el cliente, el agente debe decir que la comprobación no
  está disponible. No debe inventar un resultado.

## Privacidad y confianza

El servidor se ejecuta localmente. No tiene cuenta, clave de API, telemetría, puerto de escucha ni
llamada de red. Lee solo el JSON del caso en la solicitud y los archivos de casos públicos incluidos
en el paquete instalado. Las etiquetas, acciones, citas y explicaciones son texto no confiable; el
servidor nunca las ejecuta. La confianza del espacio de trabajo y la aprobación de herramientas del
cliente siguen aplicándose, y el cliente de IA elegido puede enviar las entradas y los resultados a
su proveedor.

## Instalar después de la publicación

Estos comandos solo estarán disponibles después de publicar `objective-morality` 0.10.0 y
`objective-morality-mcp` 0.1.0:

```sh
python3 -m pip install objective-morality-mcp==0.1.0
# o usa el lanzador aislado:
uvx objective-morality-mcp==0.1.0
```

Para la ruta del plugin de Claude Code, añade el mercado del repositorio e instala el plugin después
de publicar el paquete del servidor:

```sh
claude plugin marketplace add mthomason/ObjectiveMorality
claude plugin install objective-morality@objective-morality-tools
```

El registro directo de Codex y las configuraciones de VS Code usan el mismo comando `uvx`. Antes de
la publicación, deben apuntar al intérprete local descrito abajo.

## Instalar antes de la publicación (wheelhouse local)

El servidor aún no está en PyPI. Construye un wheelhouse desde este repositorio e instálalo en un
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

La ruta `uvx` no se actualiza sola; cambia la versión fijada en la configuración del cliente. Si hay
un paquete antiguo en caché, `uv cache clean` limpia la caché de uv.

Codex: elimina la tabla `[mcp_servers.objective-morality]` de `~/.codex/config.toml`.

VS Code: elimina la entrada `objective-morality` de la configuración MCP del espacio de trabajo o del
perfil.

## Compatibilidad y estado

| Elemento | Valor |
| --- | --- |
| Distribución del servidor | `objective-morality-mcp` 0.1.0 (preparación de versión; aún no publicada) |
| Motor probado | `objective-morality` 0.10.0 (preparación de versión; aún no publicado) |
| Rango del SDK de MCP | `mcp>=2.3,<3` |
| Python | 3.11 o posterior |
| Transportes | solo stdio |
| Red | Ninguna en ejecución; `uvx` puede descargar paquetes en el primer lanzamiento |

El paquete del servidor tiene sus propias pruebas para un cliente stdio real, paridad semántica con
las superficies de Python y CLI, solicitudes de protocolo mal formadas, entrada de dominio inválida,
presupuestos y empaquetado aislado. El plugin de Claude Code se instaló desde un mercado local en un
perfil limpio, y sus habilidades demo, interview y what-if se ejercitaron en procesos de cliente
separados. El registro directo de Codex y el ciclo de instalación/lista/eliminación de su plugin
portátil se validaron con Codex CLI 0.177.4; VS Code aceptó la definición stdio mediante
`code --add-mcp`. Sus sesiones de agente autenticadas siguen sin verificar, así que no se ejecutó
ninguna llamada de chat en esos clientes.
