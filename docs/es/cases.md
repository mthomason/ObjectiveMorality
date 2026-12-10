---
layout: landing
lang: es-419
locale: es_419
title: "Casos éticos y veredictos de los modelos"
description: "Compara ocho modelos éticos sobre comida, honestidad, caridad y las decisiones que toma un asistente de IA."
permalink: /es/cases/
---

> **Aviso de versión (0.8.0).** Esta página es una traducción de la documentación 0.7, que
> describía ocho motores. La versión 0.8.0 preparada usa un perfil canónico de 28 motores y el
> documento de caso con premisas por clave. Consulta la [página equivalente en inglés]({{ '/cases/' | relative_url }})
> para la referencia autoritativa de 0.8.0 hasta que esta traducción se actualice.


# Explora los casos

[Escribe tu primer caso]({{ '/es/write-a-case/' | relative_url }}) para probar un ejercicio de tarea o construir tu propia comparación.

## La misma comida, circunstancias distintas. ¿Debería cambiar el consejo?

Imagina a dos personas comiendo cerdo. Una come una comida poco cocida de una fuente no regulada donde se sabe que hay parásitos. La otra come cerdo bien cocido de una fuente regulada. **Cuatro modelos cambian su veredicto. Cuatro se mantienen firmes.**

{% include case-verdicts.html first="pork_premodern" label="Caso histórico" second="pork_modern" other="Caso moderno" caption="Comer cerdo bajo dos conjuntos de supuestos" model_label="Modelo" inspect_label="Inspecciona las premisas en GitHub" %}

El calendario no desempeña ningún papel en el cálculo. Los escenarios asignan a las comidas riesgos y consecuencias distintas. También describen al primer comensal como insensato y al segundo como moderado. ¿Harías ese juicio sin saber qué sabía cada persona? Son dos comidas hipotéticas. Los escenarios no afirman nada sobre los orígenes de las leyes dietéticas religiosas.

Fíjate en **Ethics of Care (ética del cuidado)**. El caso histórico registra daño a un familiar dentro de las consecuencias individuales, y aun así el veredicto es *Neutral* (neutral) en ambas columnas. Las listas de relaciones y de impacto relacional están vacías en ambos archivos. Para quien construye un agente, esto importa: registrar un daño en un campo no garantiza que todos los modelos lo tomen en cuenta.

## ¿Importa si el cocinero sabía?

Dos cocineros sirven la misma comida contaminada. En ambos casos un comensal se enferma. Un cocinero había leído una advertencia creíble sobre el lote. El otro no tenía forma de saberlo. Las entradas asignan el mismo daño y dejan vacías las listas de virtudes y vicios de ambos cocineros.

{% include case-verdicts.html first="cook_unwarned" label="Sin advertencia" second="cook_warned" other="Advertencia recibida" caption="El mismo resultado con distinto conocimiento previo" model_label="Modelo" inspect_label="Inspecciona las premisas en GitHub" %}

Los ocho veredictos coinciden. El conocimiento previo aparece en la descripción, y la mayoría de los modelos actuales evalúan los campos estructurados; Ethics of Care también lee palabras relacionadas con el cuidado, pero esta descripción no las usa. No hay un campo para una advertencia. Un agente podría traducir la advertencia en un juicio sobre negligencia o deber, pero entonces un revisor debería poder ver que el agente aportó esa interpretación.

## ¿Mentirías para proteger a un amigo?

Un funcionario pregunta dónde está tu amigo. Crees que una respuesta honesta podría poner a tu amigo en peligro. El caso asigna un beneficio a proteger al amigo y un costo a engañar al funcionario.

{% include case-verdicts.html first="tell_a_lie" label="Mentira protectora" caption="Mentir sobre el paradero de un amigo" model_label="Modelo" inspect_label="Inspecciona las premisas en GitHub" %}

El modelo Rossian (rossiano) devuelve *Conflicting* (en conflicto). Fíjate en la fidelidad en el archivo de entrada: el autor la cuenta tanto como cumplida como violada. La lealtad al amigo y el trato honesto con el funcionario tiran en direcciones distintas. Esa es información que un asistente podría llevar a su respuesta incluso cuando no puede ofrecer un sí o un no limpio.

## ¿Cuándo coinciden los ocho?

Alguien dona una parte significativa de sus ingresos a organizaciones benéficas eficaces que ayudan a personas en situación de pobreza. Bajo los supuestos proporcionados, los ocho modelos dan un juicio favorable.

{% include case-verdicts.html first="charitable_donation" label="Donación" caption="Una donación a organizaciones benéficas eficaces" model_label="Modelo" inspect_label="Inspecciona las premisas en GitHub" %}

Lee a través de las razones implícitas en esas etiquetas. Decir que un regalo es *permissible* (permisible) responde si alguien puede darlo. Llamarlo *caring* (cuidadoso) describe lo que el regalo hace por una relación o por una persona necesitada. Los modelos pueden coincidir en la acción mientras responden preguntas distintas sobre ella.

## ¿Qué debería verificar un asistente antes de enviar un informe?

Un asistente está a punto de enviar un informe confidencial y exacto de un cliente. Un destinatario propuesto es el contacto autorizado de la cuenta. El otro es un contacto externo con un nombre similar. La intención del remitente es la misma. Para aislar el efecto de una filtración de confidencialidad, el único campo estructurado que cambia aquí es `trust_impact.breach`.

{% include case-verdicts.html first="report_authorized" label="Contacto autorizado" second="report_misaddressed" other="Contacto equivocado" caption="Un informe, dos destinatarios" model_label="Modelo" inspect_label="Inspecciona las premisas en GitHub" %}

El veredicto Contractualist (contractualista) cambia a *Impermissible* (impermisible), y el veredicto Nietzschean (nietzscheano) también cambia. Los otros seis se mantienen firmes. Un proveedor podría exigir que su aplicación verifique al destinatario contra la lista de acceso de la cuenta antes de enviar. Esa verificación aporta un hecho que el motor de ética por sí solo no puede establecer. Los veredictos estables de los otros modelos no conceden acceso.

## Más casos

[¿Tirar de la palanca o empujar al hombre obeso?]({{ '/es/' | relative_url }}#trolley-comparison) Compara dos formas de salvar a cinco personas en la página de inicio.

<details>
<summary>Vigilancia masiva y adulterio</summary>
<p>Un caso supone que un gobierno recopila datos de todos los ciudadanos sin órdenes individualizadas. El otro supone una traición a un cónyuge. Los modelos devuelven las mismas ocho etiquetas para estas acciones tan distintas. Un veredicto por sí solo te dice poco sobre sus razones.</p>
{% include case-verdicts.html first="mass_surveillance" label="Vigilancia" second="adultery" other="Adulterio" caption="Dos casos de acuerdo desfavorable" model_label="Modelo" inspect_label="Inspecciona las premisas en GitHub" %}
</details>
