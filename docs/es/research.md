---
layout: landing
lang: es-419
locale: es_419
title: "Investigación"
description: "Los fundamentos intelectuales de Objective Morality: qué codifican los ocho motores, cómo se relacionan con la literatura filosófica, qué han logrado otros proyectos de ética computacional y dónde nuestra interpretación es incierta o errónea."
permalink: /es/research/
---

> **Aviso de versión (0.8.0).** Esta página es una traducción de la documentación 0.7, que
> describía ocho motores. La versión 0.8.0 preparada usa un perfil canónico de 28 motores y el
> documento de caso con premisas por clave. Consulta la [página equivalente en inglés]({{ '/research/' | relative_url }})
> para la referencia autoritativa de 0.8.0 hasta que esta traducción se actualice.


# Investigación

Objective Morality devuelve ocho veredictos a partir de ocho tradiciones éticas. El motor es
un programa de Python determinista con una API pública y un registro de auditoría, pero la
pregunta interesante nunca fue *¿funciona?*, sino *¿significa algo lo que calcula?*.

Este espacio de investigación es donde hacemos esa pregunta con honestidad. Es
**investigación, no justificación**. No damos por sentado que los ocho motores representan
fielmente las tradiciones cuyos nombres llevan. Leemos la literatura primaria, comparamos
nuestras implementaciones con ella, revisamos lo que otras personas han construido y
registramos — con claridad — dónde somos fieles, dónde elegimos una interpretación entre
varias y dónde sencillamente nos equivocamos.

## Por qué existe

Un motor de ética determinista es fácil de sobrevalorar. Es fácil decir que el motor
kantiano *es* Kant, o que la coincidencia con un banco de datos *es* corrección moral.
Ninguna de las dos cosas es cierta. El propósito de este trabajo es que la distancia entre
nuestro software y la filosofía que lo sustenta sea pequeña, visible y honesta — para que un
estudiante, un docente o un proveedor de IA vea exactamente en qué se apoya.

## Alcance y no-objetivos

**Dentro del alcance:** el contenido filosófico de cada uno de los ocho motores (contrastado
con la literatura); la relación entre nuestras implementaciones y los textos originales; el
estado del arte en ética computacional; cómo evaluar la filosofía moral computacional de
forma significativa y reproducible; y un registro de deficiencias, simplificaciones y
oportunidades de investigación.

**Fuera del alcance por ahora:** modificar el algoritmo de cualquier motor (primero
investigación, luego implementación, por separado y con revisión); demostrar la conclusión
que sugiere el nombre del proyecto (estudiamos el realismo y el antirrealismo moral sin
presuponer una conclusión); reclamar verdad moral (el motor compara, no decide; estas notas
tampoco deciden).

## Orden de lectura (el contenido completo está en inglés)

1. [Bibliografía](/research/bibliography/)
2. [Trabajo previo](/research/prior-art/)
3. [Tradiciones](/research/traditions/)
4. [Experimentos del motor](/research/experiments/)
5. [Reproducir los experimentos](/research/reproduce/) — ejecuta las pruebas públicas con la versión 0.7.0.
6. [Suficiencia de premisas](/research/premise-sufficiency/) — qué premisas necesita cada motor y cuándo un conjunto parcial determina el veredicto.
7. [Agentes y MCP](/research/agents-mcp/) — cómo un agente podría usar el motor sin conocer su implementación.
8. [Metodología](/research/methodology/)
9. [Limitaciones](/research/limitations/)
10. [Próximos pasos](/research/next-steps/)

## Hallazgos principales

- Los motores clasifican premisas ya codificadas; el razonamiento filosófico vive en la entrada,
  y un contexto vacío produce cuatro veredictos GOOD.
- «Permisible» se asigna a GOOD en la escala compartida, lo que difumina la diferencia entre
  permiso, obligación y bondad.
- Hay defectos reproducibles: el motor de cuidado descarta la mayoría de los vínculos de cuidado;
  añadir relaciones puede convertir un veredicto definido en CONFLICTING; una pérdida pequeña de
  utilidad se descarta y se sustituye por el florecimiento.
- El motor nietzscheano nunca devuelve un veredicto «amo» en los casos incluidos, y el rawlsiano
  es una prueba de signo sobre un solo indicador de confianza.
- Un conjunto parcial de premisas ya determina algunos veredictos (el rawlsiano depende solo del
  signo de un entero), y los valores por defecto impiden distinguir «desconocido» de «neutral».

## Estado de 0.6 (2026-12-07)

La arquitectura 0.6 está implementada: 18 definiciones de premisas, ocho contratos de motores,
vistas tipadas, documentos de evaluación, selección de motores, perfiles seleccionados, documentos
de resultado de perfil, adaptadores seleccionados de comparación/barrido/lote y repetición de
auditoría estricta y semántica. La capa de evaluación distingue premisas suministradas, restringidas,
inaplicables y ausentes, así que una entrada parcial ya no depende de valores predeterminados.

**Estar listo no es suficiencia.** Estar listo solo significa que las premisas que lee el motor
seleccionado son exactas; no significa que la información baste filosóficamente para un veredicto
defendible. La información ausente no es información neutra, y un resultado «indeterminado» de 0.6
no demuestra que la información disponible sea lógicamente insuficiente. La versión 0.7.0 ya ofrece
el informe de suficiencia separado, la relevancia y el análisis de adquisición con modelos explícitos;
no sustituyen la preparación de 0.6 y no producen un consenso ni un veredicto agregado.

## Acerca de esta página

Esta página es el índice y resumen de investigación en español. Para no mantener tres copias
completas de notas de investigación que aún no son estables, la colección académica completa
se publica por ahora solo en inglés bajo `/research/`; el código, los valores de enumeración,
las claves JSON y la salida del programa se mantienen en inglés. Cuando los documentos se
estabilicen, se considerará una traducción completa.

La colección en inglés ha pasado por una revisión crítica asistida por IA (verificación de citas
y repetición de las pruebas); esto **no es una revisión por pares académica**, y los hallazgos
marcados como «preliminares» siguen siendo el juicio de este trabajo.

La expansión de la biblioteca del 2026-12-07 añadió fuentes primarias, material de
investigación computacional y 37 entradas de orientación de la SEP al catálogo en inglés, con el
estado, la licencia y la disponibilidad de cada elemento; no cambió ninguna conclusión sobre los
motores. La biblioteca
de investigación vive en `~/Projects/OMResearch/`, separada de este repositorio y no se
distribuye con el paquete. Este proyecto no copia ningún texto de terceros: cita y enlaza, no
reproduce.
