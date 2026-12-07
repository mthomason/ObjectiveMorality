---
layout: landing
lang: es-419
locale: es_419
title: "Integra el motor"
description: "Usa Objective Morality como guardrail de autorización (control de seguridad) con un registro de auditoría reproducible."
permalink: /es/guides/ai-guardrail/
---

# Integra el motor

Un proveedor de IA puede llamar al motor antes de que un asistente envíe una respuesta de gran consecuencia, aplicar su propia política de liberación a los veredictos y conservar un registro que un revisor pueda reproducir. La separación importante es entre **lo que el motor juzga** y **lo que el proveedor decide**.

Esta guía usa el caso del informe confidencial de la [galería de casos]({{ '/es/cases/' | relative_url }}). Una aplicación está a punto de enviar un informe confidencial y exacto de un cliente.

## La decisión

Antes de enviar, la aplicación verifica al destinatario contra una lista de acceso autoritativa:

| Evidencia de la lista de acceso | Decisión del proveedor |
| --- | --- |
| Destinatario verificado y autorizado | **Elegible** para entrega |
| Destinatario no autorizado conocido | **Bloqueado** |
| Destinatario desconocido o verificación no disponible | **Revisión** por una persona |

El motor no realiza esta comprobación. La aplicación sí. La lista de acceso es un hecho fuera del contexto moral, y el proveedor es su dueño.

## Qué juzga el motor

La aplicación aporta las premisas. Para el destinatario autorizado, el contexto no registra ninguna filtración. Para el informe mal dirigido, el único cambio estructurado es `trust_impact.breach=True`.

La descripción de la acción también forma parte de la entrada para Ethics of Care (ética del cuidado), que lee palabras relacionadas con el cuidado como help, protect y support. Reescribir la descripción puede cambiar el veredicto de ese modelo. Dos preguntas de usuario formuladas de manera distinta todavía pueden reutilizar el mismo caso guardado; reescribir la descripción del caso es una entrada distinta.

{% include case-verdicts.html first="report_authorized" label="Contacto autorizado" second="report_misaddressed" other="Contacto equivocado" caption="Un informe, dos destinatarios" model_label="Modelo" inspect_label="Inspecciona las premisas en GitHub" %}

Cuando se registra la filtración, el veredicto Contractualist (contractualista) cambia de *Permissible* (permisible) a *Impermissible* (impermisible), y el veredicto Nietzschean (nietzscheano) cambia de *Slave Good* a *Slave Bad*. Los otros seis se mantienen firmes. El motor está juzgando las premisas que recibió. No está verificando al destinatario.

## Las dos decisiones, por separado

| Capa | Pregunta | Responsable |
| --- | --- | --- |
| Motor | Dadas estas premisas, ¿qué dicen las ocho tradiciones? | Objective Morality |
| Autorización | ¿Está este destinatario en la lista de acceso? | La aplicación |
| Política de liberación | Dadas la evidencia y los juicios, ¿se puede enviar este informe? | El proveedor |

Un proveedor puede bloquear a un destinatario no autorizado incluso si todos los motores devolvieron un juicio favorable, porque el hecho de autorización es decisivo. Un proveedor también puede permitir un caso en el que algunos motores discrepan, siempre que su política lo diga. El registro de auditoría mantiene visibles ambas capas.

## La comprobación completa

```python
{% include generated/examples/guardrail.py.txt %}
```

### Ejecútalo desde una copia recién clonada

Desde la raíz de una copia recién clonada, copia el ejemplo junto a `README.md`, ejecútalo y reproduce el archivo de auditoría que escribe:

```sh
cp docs/assets/examples/guardrail.py ./guardrail.py
python3 guardrail.py
python3 -m scripts.replay_audit report_audit.json
```

El paso de copia pone el script junto al paquete `morals` para que una copia limpia pueda importarlo sin instalarlo, y el script escribe `report_audit.json` en esa misma carpeta. Los casos incluidos se cargan desde el paquete, así que no se necesita una carpeta `moral_data`.

Espera las tres rutas de autorización y la bandeja de salida:

{% include generated/guardrail-output.md %}

La aplicación busca cada destinatario en la `ACCESS_LIST` local, elige las premisas que realmente puede establecer, ejecuta el motor, aplica `decide_release` y llama a `send_report`. `send_report` agrega el ID del informe a la bandeja de salida en memoria solo cuando `decision.allowed` es verdadero. El destinatario autorizado recibe `RPT-001`; el destinatario no autorizado conocido y el destinatario desconocido no llegan a la bandeja de salida. Para el destinatario desconocido, la aplicación registra evidencia `unknown` y evalúa un contexto que dice que no se pudo verificar la autorización; no describe a ese destinatario como verificado.

## El registro de auditoría

El escenario bloqueado se guarda como `report_audit.json`:

```json
{% include generated/examples/report_audit.json.txt %}
```

El registro contiene:

- `request_id` y `timestamp`: los proporciona quien llama, no el motor.
- `engine.version` y `engine.revision`: la versión del paquete y un resumen SHA-256 sobre los archivos fuente del motor.
- `policy.version`: auméntala cuando cambie la política de liberación del proveedor.
- `authorization`: el estado, la fuente y la referencia que usó la aplicación.
- `premises`: el `MoralContext` completo que produjo los veredictos.
- `verdicts`: el valor, el núcleo y la explicación de cada motor.
- `policy.decision`: el resultado, si se permite la entrega y la razón.

Reprodúcelo desde la misma carpeta:

```sh
python3 -m scripts.replay_audit report_audit.json
```

El comando vuelve a ejecutar el motor sobre las premisas registradas, vuelve a aplicar la política a la evidencia registrada e informa comparaciones de veredictos, decisión, perfil, identidades de contrato, versión del paquete, revisión del motor, versión de la política, metadatos de revisión y versión del contrato de premisas. Sale con 0 solo ante una coincidencia estricta. Una discrepancia en la versión de la política produce una salida distinta de cero aunque los veredictos y la decisión no cambien, y la misma regla se aplica a la versión del paquete y a la revisión del motor. Si alguien edita una premisa, cambia un veredicto o cambia la evidencia de autorización, la reproducción falla.

`morals replay` usa la misma regla estricta. `morals replay FILE --allow-semantic-match` acepta una coincidencia semántica con deriva de metadatos, imprime una advertencia y sale con 0. Una coincidencia semántica exige veredictos, decisión, perfil registrado y versión de política coincidentes; la versión del paquete, la revisión o las identidades de contrato pueden diferir. No es una reproducción de la compilación original. Una discrepancia semántica o un registro inválido falla en ambos modos.

Un registro de auditoría versión 2 puede nombrar un perfil seleccionado. La repetición usa exactamente ese perfil y falla si un motor no está disponible; nunca sustituye los ocho canónicos. Si el registro contiene una implementación propia, un motor no registrado o una identidad de implementación distinta, no se admite y nunca se sustituye por código canónico. Solo la deriva de versión de contrato cuenta como deriva de metadatos. La política de autorización no cambia: la selección cambia qué veredictos se registran, no `decide_release`.

Una reproducción exitosa es una **comprobación de reproducibilidad**, no una autenticación del registro. No prueba que el registro nunca se editó. Una premisa modificada puede producir el mismo veredicto, y una edición que preserve todas las salidas pasaría. Guarda el registro en un almacén de solo anexión o firmado si necesitas establecer procedencia en lugar de reproducibilidad.

## Qué no hace el motor

- No llama a un LLM ni a un servicio de red.
- No verifica identidades, listas de acceso ni hechos fuera del contexto.
- No decide la política de liberación del proveedor.
- No promedia los ocho veredictos en una sola puntuación.
- No guarda el registro; quien llama elige el almacenamiento y la política de retención.

## Esbozo de definición de herramienta

Si expones el motor como herramienta, la entrada es la forma JSON de `MoralContext`. Un esbozo mínimo de esquema:

```json
{
  "type": "object",
  "required": ["action_description", "universalized_result", "consequences", "cooperative_outcome", "trust_impact", "agent", "duty_assessment"],
  "properties": {
    "action_description": {"type": "string"},
    "universalized_result": {"type": "object"},
    "consequences": {"type": "object"},
    "cooperative_outcome": {"type": "object"},
    "trust_impact": {"type": "object"},
    "agent": {"type": "object"},
    "duty_assessment": {"type": "object"}
  }
}
```

Un esquema JSON formal y versionado está en la [hoja de ruta]({{ '/es/roadmap/' | relative_url }}). Mientras tanto, usa el ejemplo JSON completo de [Agregar un caso]({{ '/es/guides/add-a-case/' | relative_url }}) como plantilla.

## Determinismo y versiones

No pongas la hora del reloj dentro del motor. Quien llama proporciona la marca de tiempo, el ID de la solicitud y la evidencia de autorización. La versión del motor y la revisión del código fuente se calculan automáticamente. Si cambias la política, aumenta `POLICY_VERSION`; si cambias el motor, la revisión cambia. Una reproducción que informa una discrepancia de paquete, revisión o política te dice que el registro provino de una compilación o política distinta, que es exactamente lo que un revisor necesita saber.

## Páginas relacionadas

- [Referencia del proyecto]({{ '/es/reference/' | relative_url }}#audit-trail-recipe) — los campos del registro y la API de reproducción.
- [Agregar un caso]({{ '/es/guides/add-a-case/' | relative_url }}) — la forma de entrada JSON.
- [Casos]({{ '/es/cases/' | relative_url }}) — la comparación del informe confidencial y otras.
- [Hoja de ruta]({{ '/es/roadmap/' | relative_url }}) — esquema formal, herramienta MCP y otro trabajo de integración.
