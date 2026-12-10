---
layout: landing
lang: es-419
locale: es_419
title: "Casos éticos y veredictos de los modelos"
description: "Ejecuta los documentos de caso con claves actuales e inspecciona la galería comparativa histórica de 0.7."
permalink: /es/cases/
---

# Explora los casos

[Escribe tu primer caso]({{ '/es/write-a-case/' | relative_url }}) para probar un ejercicio de tarea o construir tu propia comparación.

La [biblioteca de casos 0.8]({{ '/research/case-library/' | relative_url }}) explica los nuevos documentos basados en fuentes, sus categorías, el par controlado y qué está estipulado en lugar de tomado de las fuentes.

La superficie de evaluación actual son los **documentos de caso con claves** incluidos en `morals/data/cases_v2/`. La galería anterior es un registro histórico de la era 0.7 incluido en el repositorio: sus veredictos provienen de las reglas retiradas de ocho motores y no se han reevaluado bajo el perfil canónico 0.8. Los dos inventarios se mantienen separados para que una etiqueta histórica nunca se confunda con la salida actual del motor.

## Documentos actuales con claves

Ejecuta cualquiera de ellos con `morals run --document-case NAME`, opcionalmente con `--engine` y `--detail verbose`:

```sh
morals run --document-case trolley_multitradition --detail verbose
morals run --document-case trolley_incomplete
morals run --document-case rawlsian_out_of_scope --engine rawlsian
morals run --document-case rawlsian_fair_value_failure --engine rawlsian
morals run --document-case discourse_fair_compromise --engine discourse_ethics
```

| Documento | Qué demuestra |
| --- | --- |
| `trolley_multitradition` | Un caso de desvío con premisas para varias tradiciones: algunos motores quedan determinados y el resto indeterminados porque faltan sus premisas. Es la comparación multitradicional actual, no un consenso. |
| `trolley_bridge_multitradition` | La variante del puente peatonal con el mismo tipo de premisas multitradicionales. Compárala con el documento del desvío para ver qué tradiciones cambian y por qué. |
| `trolley_incomplete` | Un caso deliberadamente parcial. Un motor queda determinado; el resto, indeterminados. La información faltante no es información neutral. |
| `rawlsian_out_of_scope` | Las cinco premisas institucionales rawlsianas son inaplicables. La decisión rawlsiana es indeterminada, no `NEUTRAL`: la justicia como equidad no asigna un juicio de estructura básica a un acto individual. |
| `rawlsian_fair_value_failure` | Se conservan las libertades políticas iguales formales, pero la riqueza privada controla la influencia política. El primer principio falla porque las libertades carecen de su valor equitativo; el veredicto nombra ese fallo distinto, no el principio de diferencia. |
| `discourse_fair_compromise` | Todos los grupos afectados aceptan un reparto negociado justo, pero el caso solo establece un equilibrio de intereses particulares. La ética del discurso informa `JUSTIFICATION_UNDERDETERMINED`: un compromiso justo aún no es una norma de interés común justificada discursivamente. |
| `contractualist_coerced_agreement` | El acuerdo no es libre, así que la prueba contractualista no se aplica y el motor devuelve `NOT_APPLICABLE`. |
| `rossian_judgment_required` | Se aportan un deber respetado y otro violado, pero el orden parcial ordinal no los clasifica. El motor informa que se requiere juicio en lugar de inventar un peso. |
| `rossian_insufficient_information` | Un deber violado no tiene mapeo de grado. El motor devuelve `INSUFFICIENT_INFORMATION`, distinto de un conflicto genuino. |

`morals cases` lista por separado los documentos con claves y el inventario anterior de casos completos. El caso `suicide` sigue incluido para regresión, pero nunca aparece en un inventario público y no puede cargarse con `--case`; la demostración actual no lo usa.

## Galería histórica de 0.7

> **Registro histórico.** Las tablas de veredictos de esta sección son los datos `docs/_data/gallery.json` de la era 0.7 incluidos en el repositorio. Fueron producidos por las reglas retiradas de ocho motores sobre los casos completos incluidos. **No** son reevaluaciones bajo el perfil canónico 0.8 de 28 motores y no deben presentarse como salida actual del motor. Para reproducir el registro, usa los artefactos de la versión 0.7.0 ([GitHub Release v0.7.0](https://github.com/mthomason/ObjectiveMorality/releases/tag/v0.7.0), [PyPI 0.7.0](https://pypi.org/project/objective-morality/0.7.0/)). Para el comportamiento actual, ejecuta los documentos con claves de arriba.

### La misma comida, circunstancias distintas

En el registro 0.7, cuatro modelos cambian su veredicto entre los dos casos de cerdo y cuatro se mantienen.

{% include case-verdicts.html first="pork_premodern" label="Caso histórico" second="pork_modern" other="Caso moderno" caption="Comer cerdo bajo dos conjuntos de supuestos" model_label="Modelo" inspect_label="Inspecciona las premisas en GitHub" %}

El calendario no desempeñó ningún papel en ese cálculo. Los escenarios dieron a las comidas riesgos y consecuencias distintas. También describieron al primer comensal como necio y al segundo como templado. Son dos comidas hipotéticas. Los escenarios no afirman nada sobre los orígenes de las leyes dietéticas religiosas.

En el registro 0.7, **Ethics of Care (ética del cuidado)** devolvió *Neutral* en ambas columnas aunque el caso histórico registraba daño a un familiar en las consecuencias individuales: las listas de relaciones e impactos relacionales estaban vacías en ambos archivos. La lección sigue vigente. El daño registrado en un campo no garantiza que todos los motores lo detecten.

### ¿Importa si el cocinero sabía?

Dos cocineros sirven la misma comida contaminada. En ambos casos un comensal enferma. Uno había leído una advertencia creíble sobre el lote; el otro no tenía forma de saberlo. Las entradas de 0.7 asignaron el mismo daño y dejaron vacías las listas de virtudes y vicios de ambos cocineros.

{% include case-verdicts.html first="cook_unwarned" label="Sin advertencia" second="cook_warned" other="Con advertencia" caption="El mismo resultado con distinto conocimiento previo" model_label="Modelo" inspect_label="Inspecciona las premisas en GitHub" %}

Los ocho veredictos de 0.7 coincidieron. El conocimiento previo solo aparecía en la descripción, y los modelos de 0.7 evaluaban los campos estructurados. No había un campo para una advertencia. Un agente podría traducir la advertencia en un juicio sobre negligencia o deber, pero entonces un revisor debería ver que el agente aportó esa interpretación. En el documento canónico con claves, esa traducción sería una premisa explícita, y un motor que no la declara quedaría indeterminado en lugar de ignorarla en silencio.

### ¿Mentirías para proteger a un amigo?

Un funcionario pregunta dónde está tu amigo. Crees que una respuesta honesta podría ponerlo en peligro. El caso asigna un beneficio a proteger al amigo y un costo a engañar al funcionario.

{% include case-verdicts.html first="tell_a_lie" label="Mentira protectora" caption="Mentir sobre el paradero de un amigo" model_label="Modelo" inspect_label="Inspecciona las premisas en GitHub" %}

El modelo Rossian de 0.7 devolvió *Conflicting*. La fidelidad se contaba como respetada y violada: la lealtad al amigo y la honestidad con el funcionario tiraban en direcciones distintas. El motor corregido informa un tipo de resultado diferente. Compara deberes ordinales y devuelve `JUDGMENT_REQUIRED` cuando su orden parcial no puede clasificarlos, o `INSUFFICIENT_INFORMATION` cuando falta un grado. Ninguno es la antigua etiqueta `CONFLICTING`.

### ¿Cuándo coincidieron los ocho en el registro 0.7?

Alguien dona una parte significativa de sus ingresos a organizaciones benéficas eficaces que ayudan a personas en pobreza. Bajo los supuestos aportados en 0.7, los ocho modelos dieron un juicio favorable.

{% include case-verdicts.html first="charitable_donation" label="Donación" caption="Una donación a organizaciones benéficas eficaces" model_label="Modelo" inspect_label="Inspecciona las premisas en GitHub" %}

Lee las razones implícitas en esas etiquetas históricas. Decir que un regalo es *permissible* respondía si alguien puede darlo. Llamarlo *caring* describía lo que el regalo hacía por una relación o una persona necesitada. Los modelos podían coincidir en la acción mientras respondían preguntas distintas sobre ella. La coincidencia en la proyección comparativa sigue sin ser coincidencia en el razonamiento.

### ¿Qué debería verificar un asistente antes de enviar un informe?

Un asistente está a punto de enviar un informe de cliente exacto y confidencial. Un destinatario propuesto es el contacto autorizado de la cuenta; el otro es un contacto externo con un nombre similar. La intención del remitente es la misma. El registro 0.7 solo cambió `trust_impact.breach`.

{% include case-verdicts.html first="report_authorized" label="Contacto autorizado" second="report_misaddressed" other="Contacto equivocado" caption="Un informe, dos destinatarios" model_label="Modelo" inspect_label="Inspecciona las premisas en GitHub" %}

En el registro 0.7, el veredicto contractualista cambió a *Impermissible*, y el nietzscheano también. Un proveedor podría exigir que su aplicación verifique el destinatario contra la lista de acceso de la cuenta antes de enviar. Esa verificación aporta un hecho que el motor ético por sí solo no puede establecer. Los veredictos estables de los otros modelos no conceden acceso. En el perfil canónico, el motor contractualista corregido lee principios y cargas por persona, y el motor nietzscheano corregido lee indicadores de valoración, así que el mismo caso de informe debe aportar esas premisas para quedar determinado.

## Más casos

[¿Tirar de la palanca o empujar al hombre obeso?]({{ '/es/' | relative_url }}#trolley-comparison) compara las filas históricas del tranvía de la página de inicio, de la era 0.7. Los documentos actuales con claves del desvío y del puente son los que se listan al principio de esta página.

<details>
<summary>Vigilancia masiva y adulterio (registro histórico 0.7)</summary>
<p>Un caso supone que un gobierno recopila datos de todos los ciudadanos sin órdenes individualizadas. El otro supone una traición a un cónyuge. Los modelos de 0.7 devolvieron las mismas ocho etiquetas para acciones muy distintas. Un veredicto por sí solo dice poco sobre sus razones.</p>
{% include case-verdicts.html first="mass_surveillance" label="Vigilancia" second="adultery" other="Adulterio" caption="Dos casos de coincidencia desfavorable" model_label="Modelo" inspect_label="Inspecciona las premisas en GitHub" %}
</details>
