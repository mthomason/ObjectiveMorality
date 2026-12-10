---
layout: landing
lang: es-419
locale: es_419
title: "Integra el motor"
description: "Usa Objective Morality como guardrail de autorización con un registro de auditoría reproducible y con claves."
permalink: /es/guides/ai-guardrail/
---

# Integra el motor

Un proveedor de IA puede llamar al motor antes de que un asistente envíe una respuesta de gran
consecuencia, aplicar su propia política de liberación a los veredictos y conservar un registro que
un revisor pueda reproducir. La separación importante es entre **lo que el motor juzga** y **lo que
el proveedor decide**.

Esta guía usa el caso del informe confidencial de la [galería de casos]({{ '/es/cases/' | relative_url }}).
Una aplicación está a punto de enviar un informe confidencial y exacto de un cliente.

## La decisión

Antes de enviar, la aplicación verifica al destinatario contra una lista de acceso autoritativa:

| Evidencia de la lista de acceso | Decisión del proveedor |
| --- | --- |
| Destinatario verificado y autorizado | **Elegible** para entrega |
| Destinatario no autorizado conocido | **Bloqueado** |
| Destinatario desconocido o verificación no disponible | **Revisión** por una persona |

El motor no realiza esta comprobación. La aplicación sí. La lista de acceso es un hecho fuera del
documento de caso, y el proveedor es su dueño.

## Qué juzga el motor

La aplicación aporta las premisas rossianas con claves que puede establecer a partir de la evidencia:

| Evidencia de autorización | Premisas rossianas aportadas | Veredicto Rossian |
| --- | --- | --- |
| `verified_authorized` | `BENEFICENCE` respetada en `MODERATE`; sin deber violado | **Not Overridden** |
| `known_unauthorized` | `NON_MALEFICENCE` violada en `SERIOUS`; sin deber respetado | **Prima Facie Overridden** |
| `unknown` | `NON_MALEFICENCE` respetada y `FIDELITY` violada, ambas `MODERATE` | **Judgment Required** |

El motor juzga esas premisas. No ve el estado de autorización, la lista de acceso ni la política del
proveedor. El informe registra el texto de la acción, pero los motores corregidos juzgan las premisas
estructuradas; reescribir la prosa no cambia su regla en silencio.

El registro de galería de la era 0.7 siguiente evaluó los casos completos incluidos con las reglas
retiradas. Se conserva como historia y **no** es salida actual del motor. El ejemplo canónico con
claves de esta guía selecciona Rossian explícitamente.

{% include case-verdicts.html first="report_authorized" label="Contacto autorizado" second="report_misaddressed" other="Contacto equivocado" caption="Un informe, dos destinatarios (registro histórico 0.7)" model_label="Modelo" inspect_label="Inspecciona las premisas en GitHub" %}

## Las dos decisiones, por separado

| Capa | Pregunta | Responsable |
| --- | --- | --- |
| Motor | Dadas estas premisas, ¿qué dice cada motor seleccionado? | Objective Morality |
| Autorización | ¿Está este destinatario en la lista de acceso? | La aplicación |
| Política de liberación | Dadas la evidencia y los juicios, ¿se puede enviar este informe? | El proveedor |

Un proveedor puede bloquear a un destinatario no autorizado incluso si todos los motores devolvieron
un juicio favorable, porque el hecho de autorización es decisivo. Un proveedor también puede permitir
un caso en el que algunos motores discrepan, siempre que su política lo diga. El ejemplo mantiene
visibles ambas capas en su salida.

## La comprobación completa

```python
{% include generated/examples/guardrail.py.txt %}
```

### Ejecútalo desde una copia recién clonada

Desde la raíz de una copia recién clonada, copia el ejemplo junto a `README.md`, ejecútalo y
reproduce el archivo de auditoría que escribe:

```sh
cp docs/assets/examples/guardrail.py ./guardrail.py
python3 guardrail.py
python3 -m scripts.replay_audit report_audit.json
```

El paso de copia pone el script junto al paquete `morals` para que una copia limpia pueda importarlo
sin instalarlo, y el script escribe `report_audit.json` en esa misma carpeta. Los documentos
incluidos se cargan desde el paquete, así que no se necesita una carpeta `moral_data`.

Espera las tres rutas de autorización y la bandeja de salida:

{% include generated/guardrail-output.md %}

La aplicación busca cada destinatario en la `ACCESS_LIST` local, elige las premisas que realmente
puede establecer, ejecuta el motor, aplica `decide_release` y llama a `send_report`. `send_report`
agrega el ID del informe a la bandeja de salida en memoria solo cuando `decision.allowed` es
verdadero. El destinatario autorizado recibe `RPT-001`; el destinatario no autorizado conocido y el
destinatario desconocido no llegan a la bandeja de salida. Para el destinatario desconocido, la
aplicación registra evidencia `unknown` y evalúa las premisas que puede establecer para un
destinatario no verificado; nunca describe a ese destinatario como verificado.

## El registro de auditoría

El escenario bloqueado se guarda como `report_audit.json`:

```json
{% include generated/examples/report_audit.json.txt %}
```

El registro con claves de versión 4 contiene:

- `schema_version` y `document`: `"4"` y `"keyed-audit"`.
- `request_id` y `timestamp`: los proporciona quien llama, no el motor.
- `engine`: la versión del paquete, la revisión SHA-256 del código fuente, el alcance y la marca de
  no autenticación de la revisión, y la versión del contrato de premisas.
- `case`: el documento de caso con claves completo que se evaluó, incluidos la acción y las premisas.
- `profile`: los IDs de los motores seleccionados y, por motor, la versión de contrato, el ID de
  implementación, la marca de canonicalidad y la cobertura de revisión registrados.
- `verdicts`: el estado determinado, el valor, la proyección central y la explicación de cada motor
  seleccionado.
- `explanation`: una identidad SHA-256 sobre el documento de caso, el perfil y los veredictos.
- `consistency_scope`: las comprobaciones ejecutadas y las omitidas, con sus razones.

El registro cubre la **evaluación**. No contiene la evidencia de autorización de la aplicación ni el
`ReleaseDecision` del proveedor; este ejemplo los imprime por separado. Si tu rastro de auditoría
debe conservarlos, guárdalos en tu propio registro de solo anexión junto al registro del motor.

Reprodúcelo desde la misma carpeta:

```sh
python3 -m scripts.replay_audit report_audit.json
```

El comando vuelve a evaluar el caso con claves registrado bajo las implementaciones canónicas
registradas e informa por separado las comparaciones de estado, veredicto, caso, perfil, identidades
de contrato, metadatos de revisión, contrato de premisas, identidad de explicación, versión del
paquete y revisión del motor. Sale con 0 solo ante una coincidencia exacta. Editar una premisa cambia
los veredictos reevaluados, así que la coincidencia semántica falla aunque la comparación de estados
siga teniendo éxito.

`morals replay` usa la misma regla. `morals replay FILE --allow-semantic-match` acepta una
coincidencia de **metadatos**, imprime una advertencia y sale con 0. No acepta una discrepancia
semántica: los veredictos, estados, caso o perfil modificados siguen fallando. Una coincidencia
semántica es reproducibilidad, no autenticación del registro.

Un registro de caso completo de versión 1 anterior a las reglas corregidas sigue siendo reproducible
como historia. La repetición actual reevalúa sus premisas clásicas bajo el perfil corregido; un motor
que ahora lee una premisa fuera del conjunto clásico queda indeterminado, así que los veredictos
registrados no se reproducen. Para el registro v0.5.0 que muestra la
[guía de inicio]({{ '/es/guides/getting-started/' | relative_url }}), tanto la repetición estricta
como la semántica fallan, y ese es el resultado honesto. Un registro de versión 2 con perfil
seleccionado todavía se lee como un registro de caso completo seleccionado; si una implementación
propia registrada no está disponible, la repetición lo informa y no sustituye la implementación
canónica.

Una reproducción exitosa es una **comprobación de reproducibilidad**. No prueba que el registro nunca
se editó: una premisa modificada puede producir el mismo veredicto, y una edición que preserve todas
las salidas pasaría. Guarda el registro en un almacén de solo anexión o firmado si necesitas
establecer procedencia en lugar de reproducibilidad.

## Qué no hace el motor

- No llama a un LLM ni a un servicio de red.
- No verifica identidades, listas de acceso ni hechos fuera del documento de caso.
- No decide la política de liberación del proveedor.
- No promedia los veredictos de los motores seleccionados en una sola puntuación.
- No guarda el registro; quien llama elige el almacenamiento y la política de retención.

## Esbozo de definición de herramienta

Si expones el motor como herramienta, la entrada es un documento de caso con claves. Un esbozo
mínimo de esquema:

```json
{
  "type": "object",
  "required": ["format", "version", "label", "action", "premises"],
  "properties": {
    "format": {"const": "objective-morality-case"},
    "version": {"const": "1"},
    "label": {"type": "string"},
    "action": {"type": "string"},
    "premises": {"type": "object"}
  }
}
```

`morals schema` imprime el esquema draft-07 completo, incluidas las formas de entrada `value`,
`constraint` e `inapplicable`. Úsalo en lugar de copiar este esbozo en un validador. Una herramienta
que acepte claves de premisa arbitrarias también debería seleccionar su perfil y llamar a
`parse_case_document`, que rechaza las claves que el perfil no declara.

## Determinismo y versiones

No pongas la hora del reloj dentro del motor. Quien llama proporciona la marca de tiempo, el ID de la
solicitud y la evidencia de autorización. La versión del motor y la revisión del código fuente se
calculan automáticamente. Si cambias la política de liberación, versiona tu propio registro de
política por separado; no forma parte del registro de evaluación con claves. Si cambias un motor, la
revisión del código fuente cambia. Una reproducción que informa una discrepancia de paquete, revisión
o contrato te dice que el registro provino de una compilación distinta, que es exactamente lo que un
revisor necesita saber.

## Páginas relacionadas

- [Referencia del proyecto]({{ '/es/reference/' | relative_url }}#audit-trail-recipe-historical-records-and-re-evaluation) — los campos
  del registro y la API de reproducción.
- [Agregar un caso]({{ '/es/guides/add-a-case/' | relative_url }}) — la forma del documento con
  claves.
- [Casos]({{ '/es/cases/' | relative_url }}) — la comparación del informe confidencial y otras.
- [Hoja de ruta]({{ '/es/roadmap/' | relative_url }}) — esquema formal, herramienta MCP y otro
  trabajo de integración.
